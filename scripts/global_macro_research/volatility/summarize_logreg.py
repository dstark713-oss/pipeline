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
    temporal = pd.read_csv(input_dir / "temporal_stability.csv") if (input_dir / "temporal_stability.csv").exists() else pd.DataFrame()
    states = pd.read_csv(input_dir / "pit_state_metrics.csv") if (input_dir / "pit_state_metrics.csv").exists() else pd.DataFrame()
    ablation = pd.read_csv(input_dir / "feature_ablation.csv") if (input_dir / "feature_ablation.csv").exists() else pd.DataFrame()
    coefficients = pd.read_csv(input_dir / "feature_coefficients.csv") if (input_dir / "feature_coefficients.csv").exists() else pd.DataFrame()

    lines = [
        "# H3-A — Pooled Logistic Regression: результат walk-forward",
        "",
        f"- Сформировано UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Источник processing version: {metadata.get('processing_version')}",
        f"- OOS prediction rows across all WF/weight configurations: {len(predictions):,}",
        "- The primary expanding/equal_asset configuration is reported separately; the total above includes all four predefined WF/weight combinations.",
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

    lines.extend(["", "## Временная стабильность OOS", ""])
    if temporal.empty:
        lines.append("Диагностика отсутствует.")
    else:
        lines.extend([
            "Метрики рассчитаны отдельно по календарным годам и полугодиям; строки с N<30 не включаются.",
            "",
            "| H | Инструмент | Период | N | Brier | Log Loss | Balanced Acc. | MCC |",
            "|---:|---|---|---:|---:|---:|---:|---:|",
        ])
        chosen = temporal[temporal["period_type"].eq("calendar_year")]
        for _, row in chosen.iterrows():
            lines.append(f"| H{int(row['horizon'])} | {row['instrument_id']} | {row['period']} | {int(row['n'])} | {_fmt(row['brier'])} | {_fmt(row['log_loss'])} | {_fmt(row['balanced_accuracy'])} | {_fmt(row['mcc'])} |")
        half = temporal[(temporal["period_type"] == "calendar_halfyear") & (temporal["instrument_id"] == "ALL_ASSETS")]
        lines.extend(["", "Half-year pooled diagnostics (all instruments):", "",
                      "| H | Полугодие | N | Brier | Log Loss | Balanced Acc. | MCC |",
                      "|---:|---|---:|---:|---:|---:|---:|"])
        for _, row in half.iterrows():
            lines.append(f"| H{int(row['horizon'])} | {row['period']} | {int(row['n'])} | {_fmt(row['brier'])} | {_fmt(row['log_loss'])} | {_fmt(row['balanced_accuracy'])} | {_fmt(row['mcc'])} |")

    lines.extend(["", "## PIT volatility-state robustness", ""])
    if states.empty:
        lines.append("Диагностика отсутствует.")
    else:
        lines.extend([
            "LOW/MID/HIGH определяются по прошлому RV того же инструмента: rolling 756 наблюдений, минимум 252 предыдущих, квантильные пороги сдвинуты на одну строку. Текущее значение не участвует в собственном пороге.",
            "",
            "| H | Инструмент | PIT state | N | Brier | Log Loss | Balanced Acc. | MCC |",
            "|---:|---|---|---:|---:|---:|---:|---:|",
        ])
        for _, row in states.iterrows():
            lines.append(f"| H{int(row['horizon'])} | {row['instrument_id']} | {row['pit_vol_state']} | {int(row['n'])} | {_fmt(row['brier'])} | {_fmt(row['log_loss'])} | {_fmt(row['balanced_accuracy'])} | {_fmt(row['mcc'])} |")

    lines.extend(["", "## Feature ablation", ""])
    if ablation.empty:
        lines.append("Диагностика отсутствует.")
    else:
        lines.extend([
            "Каждый признак по одному исключался из pooled-модели. Модель переобучалась на каждом месячном expanding WF fold; использовались те же OOS-месяцы, purge, веса и замороженный C. Положительное ухудшение Brier относительно FULL_MODEL означает полезный вклад исключённого признака в этой спецификации.",
            "",
            "| H | Инструмент | Ablation | N | Brier | Δ Brier vs full | Log Loss | Δ Log Loss vs full | MCC |",
            "|---:|---|---|---:|---:|---:|---:|---:|---:|",
        ])
        for _, row in ablation.iterrows():
            lines.append(f"| H{int(row['horizon'])} | {row['instrument_id']} | {row['ablation']} | {int(row['n'])} | {_fmt(row['brier'])} | {_fmt(row.get('delta_brier_vs_full', float('nan')))} | {_fmt(row['log_loss'])} | {_fmt(row.get('delta_log_loss_vs_full', float('nan')))} | {_fmt(row['mcc'])} |")
    if not coefficients.empty:
        coeff = coefficients.groupby(["horizon", "model_feature"], as_index=False).agg(
            mean_abs_coefficient=("abs_coefficient", "mean"),
            mean_coefficient=("coefficient_standardized", "mean"),
            folds=("fold_month", "nunique"),
        ).sort_values(["horizon", "mean_abs_coefficient"], ascending=[True, False])
        lines.extend(["", "## Коэффициенты pooled-модели", "",
                      "| H | Признак | Средний коэффициент | Средний абсолютный коэффициент | Fold |",
                      "|---:|---|---:|---:|---:|"])
        for _, row in coeff.iterrows():
            lines.append(f"| H{int(row['horizon'])} | {row['model_feature']} | {_fmt(row['mean_coefficient'])} | {_fmt(row['mean_abs_coefficient'])} | {int(row['folds'])} |")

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
        f"- Permutation engine: {metadata.get('multiple_testing')}. При 9,999 draws минимальное Monte Carlo p-value — 0.0001 до Holm; при family size 20 минимальный Holm-adjusted уровень — 0.002. Полученное 0.002 находится на границе разрешения теста.",
        "- FFT ускоряет вычисление корреляций по всем циклическим сдвигам; Monte Carlo-выборка и plus-one p-value correction сохраняют смысл исходного теста. Это не меняет ограничений circular-shift null при структурных сдвигах режима.",
        "- Block-bootstrap интервалы учитывают группировку по датам, но остаются приближёнными; перекрывающиеся H20 targets и неодинаковые календари ограничивают независимость наблюдений.",
        "- Ни один агрегированный результат не заменяет инструментальную таблицу. Отсутствие прогноза, низкое качество прогноза и отсутствие валидной истории — разные состояния.",
        "- PIT volatility-state robustness included: LOW/MID/HIGH uses per-instrument rolling 756-observation RV_past quantiles (minimum 252 prior observations), shifted one row. Neutral-zone robustness remains excluded because no threshold was pre-approved.",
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
        "- temporal_stability.csv — годовые и полугодовые OOS-метрики.",
        "- pit_state_metrics.csv — OOS-метрики по PIT-состояниям волатильности.",
        "- feature_ablation.csv — OOS-результат leave-one-feature-out переобучения.",
        "- feature_coefficients.csv — коэффициенты стандартизированной pooled-модели по WF-fold.",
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
