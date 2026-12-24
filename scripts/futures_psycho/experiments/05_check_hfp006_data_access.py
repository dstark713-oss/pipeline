from __future__ import annotations

"""Small EIA access smoke test for H-FP-006. No research or historical backfill.

Checks:
1) EIA API v2 access to commercial crude stocks (PET.WCESTUS1.W), 5 rows.
2) EIA API v2 access to daily Brent spot (PET.RBRTE.D), 5 rows.
3) EIA WPSR archive index and the oldest/latest linked issue CSVs.
4) Each sampled archive CSV contains the commercial-crude series key WCESTUS1.

Requires a free EIA API key in EIA_API_KEY. Uses only Python's standard library.
Does not save downloaded data or expose the API key in output.
"""

import csv
import io
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import re
import sys
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen

API_BASE = "https://api.eia.gov/v2/seriesid/"
WPSR_ARCHIVE_INDEX = "https://www.eia.gov/petroleum/supply/weekly/archive/"
USER_AGENT = "FuturesPsycho-HFP006-AccessCheck/1.0"
TIMEOUT_SECONDS = 30
MAX_ARCHIVE_CSV_BYTES = 2_000_000


class AnchorParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.anchors: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            self._href = dict(attrs).get("href")
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._href is not None:
            self.anchors.append((self._href, " ".join(" ".join(self._text).split())))
            self._href = None
            self._text = []


def request_bytes(url: str, *, max_bytes: int | None = None) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        status = getattr(response, "status", 200)
        if status != 200:
            raise RuntimeError(f"HTTP status {status}")
        if max_bytes is None:
            return response.read()
        return response.read(max_bytes)


def fetch_eia_series(api_key: str, series_id: str) -> list[dict]:
    query = urlencode({"api_key": api_key, "length": 5})
    url = f"{API_BASE}{series_id}?{query}"
    payload = json.loads(request_bytes(url).decode("utf-8"))
    if payload.get("error"):
        raise RuntimeError(str(payload["error"]))
    response = payload.get("response") or {}
    rows = response.get("data")
    if not isinstance(rows, list) or not rows:
        raise RuntimeError("API response has no non-empty response.data array.")
    valid = [
        row for row in rows
        if isinstance(row, dict)
        and row.get("period") is not None
        and row.get("value") is not None
    ]
    if not valid:
        raise RuntimeError("API returned rows, but no rows contain period and value.")
    return valid


def check_api(api_key: str) -> list[dict]:
    results = []
    checks = (
        ("PET.WCESTUS1.W", "weekly commercial crude stocks"),
        ("PET.RBRTE.D", "daily Brent spot"),
    )
    for series_id, label in checks:
        rows = fetch_eia_series(api_key, series_id)
        sample = rows[0]
        results.append({
            "series_id": series_id,
            "label": label,
            "rows_returned": len(rows),
            "sample_period": sample.get("period"),
            "sample_value": sample.get("value"),
        })
        print(
            f"[OK] EIA API {label}: {series_id}; "
            f"rows={len(rows)}; sample_period={sample.get('period')} "
            f"value={sample.get('value')}"
        )
    return results


def check_wpsr_archive() -> dict:
    index_html = request_bytes(WPSR_ARCHIVE_INDEX).decode("utf-8", errors="replace")
    parser = AnchorParser()
    parser.feed(index_html)

    issue_pattern = re.compile(
        r"(?:^|/)(\\d{4})/(\\d{4}_\\d{2}_\\d{2})/"
        r"wpsr_\\d{4}_\\d{2}_\\d{2}\\.php(?:$|[?#])"
    )
    issues = []
    for href, _label in parser.anchors:
        match = issue_pattern.search(href)
        if match:
            release_date = match.group(2).replace("_", "-")
            issues.append((release_date, urljoin(WPSR_ARCHIVE_INDEX, href)))
    if not issues:
        raise RuntimeError("No dated WPSR issue links found in the official archive index.")

    issues.sort(key=lambda item: item[0])
    samples = []
    for sample_kind, (release_date, issue_url) in (
        ("oldest_linked", issues[0]),
        ("latest_linked", issues[-1]),
    ):
        issue_html = request_bytes(issue_url).decode("utf-8", errors="replace")
        issue_parser = AnchorParser()
        issue_parser.feed(issue_html)
        csv_url = None
        for href, _label in issue_parser.anchors:
            if re.search(r"(?:^|/)download/psw00\\.csv(?:$|[?#])", href, flags=re.IGNORECASE):
                csv_url = urljoin(issue_url, href)
                break
        if csv_url is None:
            raise RuntimeError(f"{sample_kind} WPSR issue has no downloadable psw00.csv link.")

        raw_csv = request_bytes(csv_url, max_bytes=MAX_ARCHIVE_CSV_BYTES)
        if not raw_csv:
            raise RuntimeError(f"{sample_kind} WPSR CSV download is empty.")
        text = raw_csv.decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        required = {"Release_Date", "Date", "Sourcekey", "Value"}
        fields = set(reader.fieldnames or [])
        if not required.issubset(fields):
            raise RuntimeError(
                f"{sample_kind} WPSR CSV schema mismatch; "
                f"expected {sorted(required)}, received {sorted(fields)}."
            )
        stock_rows = [
            row for row in reader
            if (row.get("Sourcekey") or "").strip().upper() == "WCESTUS1"
            and (row.get("Value") or "").strip()
        ]
        if not stock_rows:
            raise RuntimeError(f"{sample_kind} WPSR CSV has no populated WCESTUS1 rows.")
        sample = stock_rows[-1]
        samples.append({
            "kind": sample_kind,
            "issue_release_date": release_date,
            "issue_url": issue_url,
            "csv_url": csv_url,
            "csv_bytes_read": len(raw_csv),
            "commercial_stock_rows": len(stock_rows),
            "sample_release_date": sample.get("Release_Date"),
            "sample_data_week": sample.get("Date"),
            "sample_value": sample.get("Value"),
        })
        print(
            f"[OK] WPSR {sample_kind}: issue={release_date}; "
            f"csv_bytes_read={len(raw_csv)}; WCESTUS1_rows={len(stock_rows)}; "
            f"sample_week={sample.get('Date')}; sample_value={sample.get('Value')}"
        )

    return {
        "linked_issue_count": len(issues),
        "oldest_linked_release_date": issues[0][0],
        "latest_linked_release_date": issues[-1][0],
        "samples": samples,
    }

def write_report(api_results: list[dict], archive_result: dict) -> Path:
    report_path = Path(__file__).resolve().parents[3] / "docs" / "futures_psycho" / "HFP006_DATA_ACCESS_CHECK.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    generated = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [
        "# H-FP-006 EIA data-access smoke test",
        "",
        f"- Generated UTC: {generated}",
        "- Status: PASS (connectivity and sample schema only)",
        "- Historical backfill: NOT RUN",
        "- API key: read from EIA_API_KEY; never written to this report",
        "",
        "## EIA API v2 sample requests",
        "",
        "| Series | Purpose | Rows returned | Sample period | Sample value |",
        "|---|---|---:|---|---:|",
    ]
    for item in api_results:
        lines.append(
            f"| `{item['series_id']}` | {item['label']} | {item['rows_returned']} | "
            f"{item['sample_period']} | {item['sample_value']} |"
        )
    lines.extend([
        "",
        "## WPSR archive coverage discovered",
        "",
        f"- Linked issue pages found: {archive_result['linked_issue_count']}",
        f"- Oldest linked release: {archive_result['oldest_linked_release_date']}",
        f"- Latest linked release: {archive_result['latest_linked_release_date']}",
        "",
        "| Sample | Release date | CSV bytes read | WCESTUS1 rows | Sample data week | Sample value |",
        "|---|---|---:|---:|---|---:|",
    ])
    for item in archive_result["samples"]:
        lines.append(
            f"| {item['kind']} | {item['issue_release_date']} | {item['csv_bytes_read']} | "
            f"{item['commercial_stock_rows']} | {item['sample_data_week']} | {item['sample_value']} |"
        )
    lines.extend([
        "",
        "## Boundary",
        "",
        "This check proves only that the free EIA API and the oldest/latest linked WPSR archive CSVs can be reached and parsed. It does not download the full history, validate every archive year, reconstruct all historical vintages, or run the H-FP-006 research test. Full implementation remains gated on owner review of this report.",
        "",
    ])
    report_path.write_text("\\n".join(lines), encoding="utf-8")
    return report_path

def main() -> int:
    api_key = os.environ.get("EIA_API_KEY", "").strip()
    if not api_key:
        print(
            "[ERROR] EIA_API_KEY is not set. Register for a free key at "
            "https://www.eia.gov/opendata/register.php, then set it in the "
            "current shell. The key is read only from the environment.",
            file=sys.stderr,
        )
        return 2

    try:
        api_results = check_api(api_key)
        archive_result = check_wpsr_archive()
        report_path = write_report(api_results, archive_result)
    except HTTPError as exc:
        print(f"[FAIL] HTTP {exc.code}: {exc.reason}", file=sys.stderr)
        return 1
    except (URLError, TimeoutError, OSError, ValueError, RuntimeError) as exc:
        print(f"[FAIL] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    print("[PASS] H-FP-006 data-access smoke test passed.")
    print(f"[REPORT] {report_path}")
    print("[NEXT] No full-history download was attempted. Awaiting review before implementation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
