from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INPUT = ROOT / "data" / "gm_dataset" / "h3_b_volatility"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h3_b_volatility_report.md"


def _fmt(value) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "—"
    return f"{number:.6g}" if np.isfinite(number) else "—"


def build_report(input_dir: Path = DEFAULT_INPUT, report_path: Path = DEFAULT_REPORT) -> Path:
    metrics = pd.read_csv(input_dir / "metrics.csv")
    comparisons = pd.read_csv(input_dir / "paired_model_comparisons.csv")
    folds = pd.read_csv(input_dir / "folds.csv")
    params = pd.read_csv(input_dir / "garch_parameters.csv")
    coverage = pd.read_csv(input_dir / "coverage.csv")
    states_path = input_dir / "pit_state_metrics.csv"
    states = pd.read_csv(states_path) if states_path.exists() else pd.DataFrame()
    metadata_path = input_dir / "run_metadata.json"
    import json
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    lines = [
        "# Stage 1 / H3-B — количественный прогноз волатильности",
        "",
        "**Статус:** OOS-результат ожидает исследовательской интерпретации.",
        "",
        "## Исследовательский вопрос",
        "",
        "Проверяется прогноз суммарной реализованной дисперсии следующих H пригодных дневных close-to-close доходностей для десяти инструментов. Это daily variance proxy, не intraday Realized Volatility и не directional alpha.",
        "",
        r"\[RV^{future}_{H,t}=\sum_{i=1}^{H}r_{t+i}^{2}\]",
        "",
        "H5 и H20 оцениваются отдельно. Все модели должны прогнозировать одну и ту же кумулятивную величину на соответствующем горизонте.",
        "",
        "## Модельная организация",
        "",
        "- **GARCH(1,1):** одна pooled-модель на весь пул. Единственные параметры — общие omega, alpha и beta; общая начальная дисперсия также оценивается по объединённой обучающей истории. Нет индивидуальных параметров, коэффициентов, масштабов или отдельных моделей по тикерам. Доходности разных инструментов остаются отдельными временными последовательностями при оценке likelihood, они не склеиваются в одну искусственную последовательность.",
        "- **EWMA:** lambda = 0.94; один общий decay-параметр, индивидуальная подгонка по инструментам отсутствует.",
        "- **HAR-RV:** pooled linear regression с общими коэффициентами временных масштабов RV1/RV5/RV22 и категориальными intercepts инструментов. Target моделируется в log-space; smearing correction рассчитывается только на train.",
        "- GARCH переоценивается ежемесячно на expanding или rolling-5Y истории. EWMA использует ту же общую начальную дисперсию соответствующего train fold. HAR обучается на purged target rows.",
        "",
        "## Walk-forward и метрики",
        "",
        "- Expanding Window — основной вариант; rolling 5Y — robustness.",
        "- Месячные OOS-блоки; train target должен завершаться строго раньше начала тестового месяца.",
        "- Все модели сравниваются попарно на одинаковых датах и инструментах; пропуски прогнозов сохраняются со статусом, а не превращаются в ноль.",
        "- Основная метрика: QLIKE = mean(actual / forecast − log(actual / forecast) − 1), отношение actual/forecast ограничивается снизу 1e-12, forecast также имеет нижний floor 1e-12; ниже — лучше. Дополнительные: MAE и RMSE.",
        "- Доверительные интервалы и сравнения моделей используют circular moving-block bootstrap по decision dates, блок 40 дат.",
        "- Confirmatory family: GARCH vs EWMA и HAR vs GARCH на H5/H20 в expanding WF; Holm correction применяется к четырём сравнениям. Rolling 5Y — robustness, не расширяет confirmatory family.",
        "",
        "## OOS-метрики",
        "",
        "| H | WF | Модель | Инструмент | N | QLIKE | QLIKE 95% CI | MAE | RMSE | Forecast / realized |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    if metrics.empty:
        lines.append("| — | — | — | — | 0 | — | — | — | — | — |")
    else:
        for _, row in metrics.sort_values(["horizon", "wf_scheme", "model", "instrument_id"]).iterrows():
            ci = f"[{_fmt(row.qlike_ci95_low)}, {_fmt(row.qlike_ci95_high)}]"
            lines.append(
                f"| H{int(row.horizon)} | {row.wf_scheme} | {row.model} | {row.instrument_id} | "
                f"{int(row.n)} | {_fmt(row.qlike)} | {ci} | {_fmt(row.mae)} | "
                f"{_fmt(row.rmse)} | {_fmt(row.mean_forecast_realized_ratio)} |"
            )

    lines.extend([
        "",
        "## Парные сравнения QLIKE",
        "",
        "В таблице delta = loss(model A) − loss(model B). Отрицательное значение означает преимущество A. Для подтверждающего вывода ориентируемся на 95% block-bootstrap CI и Holm-adjusted p-value в expanding WF.",
        "",
        "| H | WF | A | B | N | Δ QLIKE A−B | 95% CI | p | Holm p (primary) |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|",
    ])
    if comparisons.empty:
        lines.append("| — | — | — | — | 0 | — | — | — | — |")
    else:
        for _, row in comparisons.sort_values(["wf_scheme", "horizon", "model_a"]).iterrows():
            ci = f"[{_fmt(row.ci95_low)}, {_fmt(row.ci95_high)}]"
            lines.append(
                f"| H{int(row.horizon)} | {row.wf_scheme} | {row.model_a} | {row.model_b} | "
                f"{int(row.n)} | {_fmt(row.mean_delta_qlike_a_minus_b)} | {ci} | "
                f"{_fmt(row.p_value)} | {_fmt(row.get('holm_p_primary_family', np.nan))} |"
            )

    lines.extend(["", "## Инструментальная неоднородность", ""])
    if not metrics.empty:
        primary = metrics.loc[metrics.wf_scheme.eq("expanding") & metrics.instrument_id.ne("ALL_ASSETS")]
        for horizon, group in primary.groupby("horizon"):
            lines.extend([
                f"### H{int(horizon)}",
                "",
                "| Инструмент | GARCH QLIKE | EWMA QLIKE | HAR QLIKE |",
                "|---|---:|---:|---:|",
            ])
            wide = group.pivot(index="instrument_id", columns="model", values="qlike")
            for iid in wide.index:
                lines.append(
                    f"| {iid} | {_fmt(wide.loc[iid].get('GARCH_1_1', np.nan))} | "
                    f"{_fmt(wide.loc[iid].get('EWMA_0_94', np.nan))} | {_fmt(wide.loc[iid].get('HAR_RV', np.nan))} |"
                )
            lines.append("")

    lines.extend(["## PIT volatility-state diagnostics", ""])
    if states.empty:
        lines.append("Диагностика отсутствует.")
    else:
        lines.extend([
            "LOW/MID/HIGH определяются по прошлой RV каждого инструмента: rolling 756 наблюдений, минимум 252 предыдущих; пороги сдвинуты на одну строку.",
            "",
            "| H | Модель | State | N | QLIKE | MAE | RMSE |",
            "|---:|---|---|---:|---:|---:|---:|",
        ])
        for _, row in states.sort_values(["horizon", "model", "pit_state"]).iterrows():
            lines.append(
                f"| H{int(row.horizon)} | {row.model} | {row.pit_state} | {int(row.n)} | "
                f"{_fmt(row.qlike)} | {_fmt(row.mae)} | {_fmt(row.rmse)} |"
            )

    lines.extend([
        "",
        "## Coverage и диагностика выполнения",
        "",
        f"- OOS folds: {len(folds)} строк в реестре; успешных: {int(folds.fold_status.eq('OK').sum()) if not folds.empty else 0}.",
        f"- GARCH unique optimizer fits: {len(params.drop_duplicates(['wf_scheme', 'fold_month'])) if not params.empty else 0}; successful: {int(params.drop_duplicates(['wf_scheme', 'fold_month']).status.eq('OK').sum()) if not params.empty and 'status' in params else 0}. Parameter rows are repeated by horizon because the same cached fit serves H5 and H20.",
        f"- Coverage rows: {len(coverage)}.",
        "- GARCH-параметры и статус оптимизатора сохранены в garch_parameters.csv; неуспешная оптимизация не подменяется прогнозом.",
        "- Отсутствие прогноза, низкое качество прогноза и отсутствие валидной истории — разные состояния.",
        "",
        "## Ограничения интерпретации",
        "",
        "- GARCH намеренно pooled без параметров по инструментам. Это строгий тест универсальной динамики, а не набор лучших индивидуальных GARCH-моделей.",
        "- HAR-RV и EWMA не сравнивались друг с другом в confirmatory family. Их QLIKE можно сопоставить описательно, но нельзя объявлять статистически подтверждённое превосходство одного над другим по этому эксперименту.",
        "- Если pooled GARCH окажется лучшей моделью, следующий отдельный эксперимент может проверить индивидуальные GARCH по тикерам. В текущий эксперимент они не входят.",
        "- EWMA lambda фиксирована на 0.94; это не результат оптимизации lambda.",
        "- HAR использует общие временные коэффициенты и instrument intercepts. Это не доказывает одинаковую динамику распределений инструментов.",
        "- Метрики ALL_ASSETS взвешены по строкам; таблица по инструментам нужна, чтобы не скрыть неоднородность за pooled average.",
        "- Brent, Gold и Copper сохраняют VENDOR_CONTINUOUS_ASSUMPTION: результаты не подтверждают same-contract returns или исполнимый futures P&L.",
        "- Ни один результат H3-B не является готовым Risk Module, портфельным тестом или доказательством survival/MDD улучшения.",
        "",
        "## Машиночитаемые артефакты",
        "",
        "- feature_target_panel.csv — PIT HAR inputs, future RV targets, даты и статусы.",
        "- oos_predictions.csv — OOS прогнозы GARCH/EWMA/HAR и фактическая RV.",
        "- metrics.csv — метрики по модели, горизонту, WF и инструменту.",
        "- paired_model_comparisons.csv — paired QLIKE bootstrap и Holm correction.",
        "- garch_parameters.csv — общие параметры pooled GARCH по fold.",
        "- folds.csv — геометрия train/test и статусы выполнения.",
        "- coverage.csv — coverage по инструментам и горизонтам.",
        "- pit_state_metrics.csv — качество в PIT LOW/MID/HIGH состояниях.",
        "- run_metadata.json — fingerprint данных, модельные ограничения и параметры запуска.",
        "",
    ])
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build H3-B report from saved machine outputs.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    print(f"H3-B report written: {build_report(args.input_dir, args.report)}")


if __name__ == "__main__":
    main()
