from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB = PROJECT_ROOT / "data" / "processed" / "moex_daily_adjusted.sqlite"
SECID = "T"
EFFECTIVE_DATE = "2026-04-17"
ACTION_ID = "T_2026_1_TO_10"
PRICE_FIELDS = (
    "adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close",
    "adjusted_legalcloseprice", "adjusted_waprice", "adjusted_marketprice2",
    "adjusted_marketprice3", "adjusted_admittedquote",
)
VOLUME_FIELD = "adjusted_volume"


def quote(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def inspect_database(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"Adjusted SQLite not found: {path}")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        cols = {r["name"].lower(): r["name"] for r in conn.execute(
            'PRAGMA table_info("adjusted_daily_bars")'
        )}
        required = {"secid", "tradedate", "boardid", "close", "adjusted_close", "adjusted_volume",
                    "price_adjustment_factor", "volume_adjustment_factor",
                    "corporate_action_id", "adjustment_status"}
        missing = sorted(required - set(cols))
        if missing:
            raise RuntimeError(f"adjusted_daily_bars missing required columns: {missing}")

        secid, date = quote(cols["secid"]), quote(cols["tradedate"])
        ticker_rows = conn.execute(
            f'SELECT {date} AS d, {quote(cols["close"])} AS raw_close, '
            f'{quote(cols["adjusted_close"])} AS adj_close, '
            f'{quote(cols["boardid"])} AS board '
            f'FROM adjusted_daily_bars WHERE UPPER({secid})=? '
            f'ORDER BY {date}, {quote(cols["boardid"])}',
            (SECID,),
        ).fetchall()
        if not ticker_rows:
            raise RuntimeError("No SECID=T rows found.")
        pre = [r for r in ticker_rows if str(r["d"])[:10] < EFFECTIVE_DATE]
        post = [r for r in ticker_rows if str(r["d"])[:10] >= EFFECTIVE_DATE]
        if not pre or not post:
            raise RuntimeError("Need both pre-split and post-split T observations to validate.")
        pre_dates = sorted({str(r["d"])[:10] for r in pre})
        post_dates = sorted({str(r["d"])[:10] for r in post})
        # Select nearest observations with valid raw AND adjusted closes.
        # A date can contain duplicate boards/rows, some with NULL close fields.
        valid_pre = [r for r in pre if r["raw_close"] is not None
                     and r["adj_close"] is not None
                     and float(r["raw_close"]) > 0 and float(r["adj_close"]) > 0]
        valid_post = [r for r in post if r["raw_close"] is not None
                      and r["adj_close"] is not None
                      and float(r["raw_close"]) > 0 and float(r["adj_close"]) > 0]
        if not valid_pre or not valid_post:
            null_raw_pre = sum(1 for r in pre if r["raw_close"] is None)
            null_raw_post = sum(1 for r in post if r["raw_close"] is None)
            raise RuntimeError(
                "Cannot validate T split: no positive non-NULL raw_close/adjusted_close "
                f"pair on both sides (NULL raw_close pre={null_raw_pre}/{len(pre)}, "
                f"post={null_raw_post}/{len(post)})."
            )
        # Prefer TQBR among rows on the nearest valid date; never select NULL prices.
        def choose_valid(rows, nearest_date):
            day = [r for r in rows if str(r["d"])[:10] == nearest_date]
            day.sort(key=lambda r: (str(r["board"] or "") != "TQBR",
                                   str(r["board"] or "")))
            return day[0]
        last_valid_pre_date = max(str(r["d"])[:10] for r in valid_pre)
        first_valid_post_date = min(str(r["d"])[:10] for r in valid_post)
        last_pre = choose_valid(valid_pre, last_valid_pre_date)
        first_post = choose_valid(valid_post, first_valid_post_date)
        raw_ratio = float(last_pre["raw_close"]) / float(first_post["raw_close"])
        adjusted_boundary_ratio = (
            float(last_pre["adj_close"]) / float(first_post["adj_close"])
        )
        pre_markers = [r for r in pre if r["d"] is not None]
        marked = sum(1 for r in pre_markers if r["d"] and
                     str(r["d"])[:10] < EFFECTIVE_DATE and
                     conn.execute(
                         f'SELECT {quote(cols["corporate_action_id"])} FROM adjusted_daily_bars '
                         f'WHERE UPPER({secid})=? AND {date}=? AND '
                         f'{quote(cols["boardid"])}=?',
                         (SECID, r["d"], r["board"]),
                     ).fetchone()[0] == ACTION_ID)
        if 7.0 <= raw_ratio <= 13.0:
            ratio_status = "PASS"
        else:
            ratio_status = "BLOCK"
        return {
            "rows": len(ticker_rows), "pre_rows": len(pre), "post_rows": len(post),
            "last_pre_date": pre_dates[-1], "first_post_date": post_dates[0],
            "last_pre_raw_close": last_pre["raw_close"],
            "first_post_raw_close": first_post["raw_close"],
            "raw_price_ratio_pre_over_post": raw_ratio,
            "current_adjusted_boundary_ratio": float(last_pre["adj_close"]) / float(first_post["adj_close"]),
            "projected_boundary_ratio_after_factor": adjusted_boundary_ratio,
            "raw_ratio_validation": ratio_status,
            "already_marked_pre_rows": marked,
            "columns": cols,
        }
    finally:
        conn.close()


def apply_adjustment(path: Path, dry_run: bool = True) -> dict:
    audit = inspect_database(path)
    if audit["raw_ratio_validation"] != "PASS":
        raise RuntimeError(
            f"Split boundary validation failed: raw pre/post ratio="
            f"{audit['raw_price_ratio_pre_over_post']:.4f}; refusing mutation."
        )
    if audit["already_marked_pre_rows"] == audit["pre_rows"]:
        audit["status"] = "ALREADY_APPLIED"
        return audit
    if audit["already_marked_pre_rows"] != 0:
        raise RuntimeError("Partial prior application detected; refusing to risk double-adjustment.")
    current_scale = audit["current_adjusted_boundary_ratio"]
    if not 7.0 <= current_scale <= 13.0:
        raise RuntimeError(
            f"Adjusted series boundary ratio is {current_scale:.4f}, not near 10:1. "
            "It may already be adjusted or contain mixed scales; refusing double-adjustment."
        )
    if dry_run:
        audit["status"] = "DRY_RUN_VALIDATED"
        return audit

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup = path.with_name(path.stem + f".pre_T_split_20260417_{stamp}.sqlite")
    if backup.exists():
        raise FileExistsError(f"Refusing to overwrite existing safety backup: {backup}")
    shutil.copy2(path, backup)

    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("BEGIN IMMEDIATE")
        cols = {r[1].lower(): r[1] for r in conn.execute(
            'PRAGMA table_info("adjusted_daily_bars")'
        )}
        price_fields = [f for f in PRICE_FIELDS if f in cols]
        if "adjusted_close" not in price_fields or VOLUME_FIELD not in cols:
            raise RuntimeError("Expected adjusted price/volume fields unavailable.")
        price_factor_col = quote(cols["price_adjustment_factor"])
        volume_factor_col = quote(cols["volume_adjustment_factor"])
        action_col = quote(cols["corporate_action_id"])
        status_col = quote(cols["adjustment_status"])
        secid_col, date_col = quote(cols["secid"]), quote(cols["tradedate"])

        pre_filter = f'UPPER({secid_col})=? AND {date_col} < ?'
        pre_rows = conn.execute(
            f'SELECT rowid FROM adjusted_daily_bars WHERE {pre_filter}',
            (SECID, EFFECTIVE_DATE),
        ).fetchall()
        for field in price_fields:
            fcol = quote(cols[field])
            conn.execute(
                f'UPDATE adjusted_daily_bars SET {fcol}={fcol}/10.0 WHERE {pre_filter}',
                (SECID, EFFECTIVE_DATE),
            )
        vcol = quote(cols[VOLUME_FIELD])
        conn.execute(
            f'UPDATE adjusted_daily_bars SET {vcol}={vcol}*10.0 WHERE {pre_filter}',
            (SECID, EFFECTIVE_DATE),
        )
        conn.execute(
            f'UPDATE adjusted_daily_bars SET '
            f'{price_factor_col}=COALESCE({price_factor_col},1.0)/10.0, '
            f'{volume_factor_col}=COALESCE({volume_factor_col},1.0)*10.0, '
            f'{action_col}=?, {status_col}="ADJUSTED" WHERE {pre_filter}',
            (ACTION_ID, SECID, EFFECTIVE_DATE),
        )
        post_filter = f'UPPER({secid_col})=? AND {date_col} >= ?'
        conn.execute(
            f'UPDATE adjusted_daily_bars SET {action_col}=?, '
            f'{status_col}="POST_ACTION_NATIVE_SCALE" WHERE {post_filter}',
            (ACTION_ID, SECID, EFFECTIVE_DATE),
        )
        conn.commit()
        audit["adjusted_pre_rows"] = len(pre_rows)
        audit["backup"] = str(backup)
        audit["status"] = "APPLIED"
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    # Postcondition: the scale-adjusted adjacent boundary should be economically continuous.
    verified = inspect_database(path)
    boundary = verified["current_adjusted_boundary_ratio"]
    if not 0.70 <= boundary <= 1.30:
        shutil.copy2(backup, path)
        raise RuntimeError(
            f"Postcondition failed: adjusted pre/post close ratio={boundary:.4f}. "
            f"Original database restored from {backup}; investigate before retrying."
        )
    audit["post_adjustment_boundary_ratio"] = boundary
    audit["postcondition"] = "PASS"
    audit["backup"] = str(backup)
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply and audit T 1:10 split adjustment.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--apply", action="store_true", help="Mutate DB; without this flag only validate.")
    args = parser.parse_args()
    result = apply_adjustment(args.db, dry_run=not args.apply)
    result["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
