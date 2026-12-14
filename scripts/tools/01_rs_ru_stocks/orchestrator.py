from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from degradation import evaluate_degradation
from signals import generate_signals

REPORT_DIR = PROJECT_ROOT / "docs" / "tools" / "rs_ru_stocks"
REPORT_PATH = REPORT_DIR / "latest.md"
MACHINE_DIR = PROJECT_ROOT / "data" / "output" / "rs_ru_stocks"
METRICS_PATH = PROJECT_ROOT / "data" / "interim" / "stock_picking" / "models" / "daily_model_metrics.parquet"


def _fmt_score(value: float) -> str:
    return f"{value:.6f}"


def _render_table(candidates: list[dict]) -> list[str]:
    lines = ["| Место | SECID | Score |", "|---:|---|---:|"]
    for row in candidates:
        lines.append(f"| {row['rank']} | {row['secid']} | {_fmt_score(row['score'])} |")
    return lines


def _render_report(signals: dict, monitor: dict, generated_at: str) -> str:
    shared = signals["shared"]
    rs = signals["rs"]
    ridge = signals["ridge"]
    lines = [
        "# RS 240/60 + Ridge H20: актуальные сигналы",
        "",
        f"- Дата сигнала: **{signals['as_of_date']}**",
        f"- Сформировано UTC: {generated_at}",
        f"- Данные по: {signals['data_through']}",
        f"- PIT TOP50: {shared['latest_cohort_size']} бумаг; валидные adjusted close: {shared['latest_valid_adjusted_closes']}",
        f"- Полных кандидатов для моделей: {shared['feature_complete_candidates']}",
        f"- Общий статус: **{monitor['overall_status']}**",
        "",
        "## RS 240/60 TOP10",
        "",
        f"Статус: **{monitor['rs']['status']}**. Метод: замороженный cross-sectional rank 240/60.",
        "",
        *_render_table(rs["candidates"]),
        "",
        "## Ridge Target B / H20 TOP10",
        "",
        f"Статус: **{monitor['ridge']['status']}**.",
        "",
    ]
    if ridge["candidates"]:
        lines.extend(_render_table(ridge["candidates"]))
    else:
        lines.append("Сигнал недоступен: Ridge заблокирован проверками качества или недостатком данных.")

    diag = ridge["diagnostics"]
    lines += [
        "",
        "### Параметры актуального Ridge",
        "",
        f"- Версия расчёта: {diag.get('model_version', 'unavailable')}",
        f"- Обучающих строк: {diag.get('training_rows', 0)}",
        f"- Обучающий период: {diag.get('training_start', 'NA')} — {diag.get('training_end', 'NA')}",
        f"- Последняя дата созревшей метки: {diag.get('training_last_label_endpoint', 'NA')}",
        f"- Alpha: {diag.get('alpha', 'NA')}",
        f"- Признаков: {len(diag.get('feature_columns', []))}",
        "",
        "## Деградационный мониторинг",
        "",
        f"### RS: {monitor['rs']['status']}",
        *[f"- {reason}" for reason in monitor["rs"]["reasons"]],
        "",
        f"### Ridge: {monitor['ridge']['status']}",
        *[f"- {reason}" for reason in monitor["ridge"]["reasons"]],
        "",
        f"### Исторический OOS монитор: {monitor['ridge']['historical_oos']['status']}",
        f"- {monitor['ridge']['historical_oos'].get('reason', 'нет данных')}",
        f"- Research evidence: **{monitor['ridge']['historical_oos'].get('evidence_status', 'INCOMPLETE')}**",
        f"- Paired OOS dates: {monitor['ridge']['historical_oos'].get('paired_oos_dates', 0)}",
    ]
    historical = monitor["ridge"]["historical_oos"]
    if historical.get("fold_coverage"):
        lines += ["", "| Fold | Paired dates |", "|---|---:|"]
        for fold, count in historical["fold_coverage"].items():
            lines.append(f"| {fold} | {count} |")
        if historical.get("lockbox_note"):
            lines += ["", "- " + historical["lockbox_note"]]
    if historical.get("windows"):
        lines += [
            "",
            f"Последний исторический OOS бар: {historical.get('last_oos_date')} "
            f"(возраст {historical.get('age_calendar_days')} календарных дней).",
            "",
            "| Окно | Дат | Ridge lift | RS lift | Разница Ridge − RS |",
            "|---:|---:|---:|---:|---:|",
        ]
        for window, values in historical["windows"].items():
            lines.append(
                f"| {window} | {values['n_dates']} | {values['ridge_mean_lift']:.6f} | "
                f"{values['rs_mean_lift']:.6f} | {values['ridge_minus_rs_mean_lift']:.6f} |"
            )
    else:
        lines.append(f"- Исторический OOS монитор: {historical.get('reason', 'недоступен')}")

    lines += [
        "",
        "## Ограничения и правила использования",
        "",
        "- Ridge при каждом запуске переобучается на всех доступных complete-case Target B метках H20, чей endpoint строго раньше даты сигнала. В будущие метки модель не заглядывает.",
        "- RS и Ridge ранжируют один и тот же complete-case PIT TOP50 срез. Score моделей не смешиваются.",
        "- BLOCKED источник не используется. Проблема Ridge сама по себе не отключает RS.",
        "- DEGRADED означает предупреждение о текущих проверках или свежем OOS-свидетельстве. STALE означает устаревшее историческое свидетельство и само по себе не ухудшает статус текущего сигнала.",
        "- Исторический OOS монитор использует wf1–wf4 и ранее просмотренный final_lockbox для полной исторической диагностики; lockbox не является нетронутым независимым подтверждением.",
        "- Это генератор исследовательских сигналов, не торговая инструкция. Размер позиции, исполнение, комиссии и решение о сделке остаются вне этого инструмента.",
        "",
    ]
    return "\n".join(lines)


def run() -> dict:
    generated_at = datetime.now(timezone.utc).isoformat()
    signals = generate_signals()
    monitor = evaluate_degradation(signals, METRICS_PATH)
    report = _render_report(signals, monitor, generated_at)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    MACHINE_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report, encoding="utf-8")

    payload = {
        "generated_at_utc": generated_at,
        "signals": signals,
        "degradation": monitor,
        "report_path": str(REPORT_PATH.relative_to(PROJECT_ROOT)),
    }
    json_path = MACHINE_DIR / "latest.json"
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    history_dir = MACHINE_DIR / "history"
    history_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (history_dir / f"{signals['as_of_date']}_{stamp}.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    return {
        "report_path": REPORT_PATH,
        "json_path": json_path,
        "as_of_date": signals["as_of_date"],
        "overall_status": monitor["overall_status"],
        "rs_status": monitor["rs"]["status"],
        "ridge_status": monitor["ridge"]["status"],
    }


def main() -> int:
    print("=" * 68)
    print("RS 240/60 + RIDGE H20 | CURRENT SIGNAL GENERATOR")
    print("=" * 68)
    print(f"Project: {PROJECT_ROOT}")
    print("Building current signals from the latest completed PIT panel session...")
    result = run()
    print("")
    print(f"Signal date: {result['as_of_date']}")
    print(f"Overall status: {result['overall_status']}")
    print(f"RS: {result['rs_status']} | Ridge: {result['ridge_status']}")
    print(f"Report: {result['report_path']}")
    print(f"Machine output: {result['json_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
