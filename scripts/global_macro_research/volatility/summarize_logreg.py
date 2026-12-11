from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INPUT = ROOT / "data" / "gm_dataset" / "h3_a_logreg"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h3_a_logreg_report.md"


def _fmt(value, digits=4):
    return "—" if pd.isna(value) else f"{float(value):.{digits}f}"


def build_report(input_dir: Path, report_path: Path) -> Path:
    required = ["metrics.csv", "folds.csv", "coverage.csv", "run_metadata.json", "oos_predictions.csv"]
    missing = [name for name in required if not (input_dir / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing H3-A result files in {input_dir}: {missing}")

    metrics = pd.read_csv(input_dir / "metrics.csv")
    folds = pd.read_csv(input_dir / "folds.csv")
    coverage = pd.read_csv(input_dir / "coverage.csv")
    predictions = pd.read_csv(input_dir / "oos_predictions.csv")
    metadata = json.loads((input_dir / "run_metadata.json").read_text(encoding="utf-8"))

    lines = [
        "# H3-A — Pooled Logistic Regression: результат walk-forward",
        "",
        f"- Сформировано UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Источник processing version: {metadata.get('processing_version')}",
        f"- OOS прогнозов: {len(predictions):,}",
        f"- Fold-записей: {len(folds):,}",
        f"- Инструментов: {len(metadata.get('assets', []))}",
        f"- Горизонты: {', '.join(map(str, metadata.get('horizons', [])))}",
        "",
        "> Это автоматически сформированный отчёт по локальным машинным результатам. Он не присваивает гипотезе статус Survived/Conditionally Survived/Killed и не подменяет исследовательскую интерпретацию.",
        "",
        "## Зафиксированная спецификация",
        "",
        f"- Модель: {metadata.get('model')}.",
        f"- Признаки: {', '.join(metadata.get('features', []))}.",
        f"- Walk-forward: {metadata.get('oos_fold')}.",
        f"- Purge: {metadata.get('purge')}.",
        f"- Внутренний подбор C: {metadata.get('inner_validation')}.",
        f"- Схемы весов: {', '.join(metadata.get('weight_schemes', []))}.",
        f"- Baseline: {metadata.get('baseline')}.",
        f"- Неопределённость: {metadata.get('uncertainty')}.",
        f"- Multiple testing: {metadata.get('multiple_testing')}.",
        "",
        "## Основная конфигурация: Expanding + equal asset weights",
        "",
        "Основные метрики — Brier Score и Log Loss. Меньше означает лучше. Balanced Accuracy и MCC — диагностические показатели классификации.",
        "",
        "| Горизонт | Инструмент | N | Доля класса 1 | Brier (95% CI) | Log Loss (95% CI) | Balanced Acc. | MCC | ECE | Mean P | Spearman ρ | Holm p |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    primary = metrics[
        (metrics["wf_scheme"] == "expanding")
        & (metrics["weight_scheme"] == "equal_asset")
        & (~metrics["instrument_id"].isin(["ALL", "MACRO_AVERAGE"]))
    ].sort_values(["horizon", "instrument_id"])
    for _, row in primary.iterrows():
        brier_ci = f"{_fmt(row['brier'])} ({_fmt(row['brier_ci95_low'])}–{_fmt(row['brier_ci95_high'])})"
        loss_ci = f"{_fmt(row['log_loss'])} ({_fmt(row['log_loss_ci95_low'])}–{_fmt(row['log_loss_ci95_high'])})"
        lines.append(
            f"| H{int(row['horizon'])} | {row['instrument_id']} | {int(row['n'])} | "
            f"{_fmt(row['positive_rate'])} | {brier_ci} | {loss_ci} | "
            f"{_fmt(row['balanced_accuracy'])} | {_fmt(row['mcc'])} | "
            f"{_fmt(row['calibration_error_10bin'])} | {_fmt(row['mean_probability'])} | "
            f"{_fmt(row['association_spearman_rho'])} | {_fmt(row['association_p_holm_20'])} |"
        )

    lines.extend([
        "",
        "## Сравнение заранее заданных WF/weight robustness-вариантов",
        "",
        "| Горизонт | WF | Веса | Агрегация | N | Brier | Log Loss | Balanced Acc. | MCC |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|",
    ])
    aggregate = metrics[metrics["instrument_id"].isin(["ALL", "MACRO_AVERAGE"])].sort_values(
        ["horizon", "wf_scheme", "weight_scheme", "instrument_id"]
    )
    for _, row in aggregate.iterrows():
        lines.append(
            f"| H{int(row['horizon'])} | {row['wf_scheme']} | {row['weight_scheme']} | {row['instrument_id']} | "
            f"{int(row['n'])} | {_fmt(row['brier'])} | {_fmt(row['log_loss'])} | "
            f"{_fmt(row['balanced_accuracy'])} | {_fmt(row['mcc'])} |"
        )

    lines.extend([
        "",
        "## Покрытие данных",
        "",
        "| Горизонт | Инструмент | Decision rows | Feature-valid | Target-valid | Model-eligible | Доля класса 1 |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ])
    for _, row in coverage.sort_values(["horizon", "instrument_id"]).iterrows():
        lines.append(
            f"| H{int(row['horizon'])} | {row['instrument_id']} | {int(row['decision_rows'])} | "
            f"{int(row['feature_valid_rows'])} | {int(row['target_valid_rows'])} | "
            f"{int(row['model_eligible_rows'])} | {_fmt(row['positive_rate'])} |"
        )

    skipped = folds[folds["fold_status"] != "OK"] if not folds.empty else folds
    lines.extend([
        "",
        "## WF-диагностика",
        "",
        f"- Успешные fold: {int((folds['fold_status'] == 'OK').sum()) if not folds.empty else 0}.",
        f"- Пропущенные/ошибочные fold: {len(skipped)}.",
    ])
    if len(skipped):
        lines.extend(["", "| Горизонт | WF | Веса | Месяц | Статус |", "|---:|---|---|---|---|"])
        for _, row in skipped.head(100).iterrows():
            lines.append(
                f"| H{int(row['horizon'])} | {row['wf_scheme']} | {row['weight_scheme']} | "
                f"{row['fold_month']} | {row['fold_status']} |"
            )

    lines.extend([
        "",
        "## Интерпретационные ограничения",
        "",
        "- Это классификация роста будущей суммы квадратов дневных логарифмических доходностей относительно сопоставимого прошлого окна. Она не прогнозирует абсолютный уровень волатильности и не является directional alpha.",
        "- Calibration error — ECE по десяти фиксированным равным интервалам вероятности; Brier и Log Loss остаются основными proper scoring rules.",
        "- Дневные close-to-close данные дают proxy, а не intraday Realized Volatility.",
        "- H означает число пригодных наблюдений каждого инструмента; одинаковый H не означает одинаковое календарное время.",
        "- Decision dates берутся из канонического global_macro_decision_panel.sqlite; fingerprint/version сверяются с processed DB.",
        "- Повторные календарные решения с тем же последним известным close удалены внутри инструмента; в обучении/оценке остаётся первое состояние после нового close, чтобы не считать один и тот же прогноз многократно.",
        "- Brent, Gold и Copper сохраняют VENDOR_CONTINUOUS_ASSUMPTION; результат не подтверждает same-contract futures returns или исполнимый P&L.",
        "- Baseline-модель не использовалась по отдельному решению для H3-A. Поэтому метрики характеризуют абсолютное OOS-качество классификатора, но не дают сравнительного uplift относительно простого прогноза.",
        "- Holm p-value относится к circular-shift тесту временного соответствия вероятностей и классов, а не к сравнению с baseline. Предполагает достаточную временную стабильность для интерпретации циклического сдвига.",
        f"- Permutation engine: {metadata.get('multiple_testing')}. Минимальная Monte Carlo p-value при 9,999 draws — 0.0001 до Holm; это устраняет прежний потолок разрешения 0.002.",
        "- FFT ускоряет вычисление корреляций по всем циклическим сдвигам; Monte Carlo-выборка и plus-one p-value correction сохраняют смысл исходного теста. Это не меняет ограничений circular-shift null при структурных сдвигах режима.",
        "- Block-bootstrap интервалы учитывают группировку по датам, но остаются приближёнными; перекрывающиеся H20 targets и неодинаковые календари ограничивают независимость наблюдений.",
        "- Ни один агрегированный результат не заменяет инструментальную таблицу. Отсутствие прогноза, низкое качество прогноза и отсутствие валидной истории — разные состояния.",
        "- PIT market-state stratification и neutral-zone robustness в этот первый прогон не включены: правило состояния и граница нейтральной зоны не были отдельно утверждены. Следовательно, state-robustness этим отчётом не подтверждается.",
        "- Этот отчёт не присваивает итоговый исследовательский статус. Решение принимается после анализа OOS-результатов и robustness-проверок.",
        "",
        "## Машиночитаемые артефакты",
        "",
        "- feature_target_panel.csv — PIT-признаки, target и причины отсутствия.",
        "- oos_predictions.csv — только walk-forward прогнозы и реализованные классы.",
        "- metrics.csv — инструментальные и агрегированные метрики с интервалами.",
        "- folds.csv — геометрия каждого train/test fold и выбранный C.",
        "- coverage.csv — покрытие по инструментам и горизонтам.",
        "- run_metadata.json — версия данных и параметры запуска.",
        "",
    ])
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def main():
    parser = argparse.ArgumentParser(description="Translate H3-A CSV outputs into a Markdown report.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    path = build_report(args.input_dir, args.report)
    print(f"H3-A report written: {path}")


if __name__ == "__main__":
    main()
