# RS 240/60 + Ridge H20: актуальные сигналы

- Дата сигнала: **2026-12-24**
- Сформировано UTC: 2026-12-24T17:28:51.839102+00:00
- Данные по: 2026-12-24
- PIT TOP50: 50 бумаг; валидные adjusted close: 50
- Полных кандидатов для моделей: 49
- Общий статус: **HEALTHY**

## RS 240/60 TOP10

Статус: **HEALTHY**. Метод: замороженный cross-sectional rank 240/60.

| Место | SECID | Score |
|---:|---|---:|
| 1 | CNRU | 1.000000 |
| 2 | SIBN | 0.979167 |
| 3 | LKOH | 0.958333 |
| 4 | TATN | 0.937500 |
| 5 | FLOT | 0.916667 |
| 6 | HYDR | 0.895833 |
| 7 | POSI | 0.875000 |
| 8 | DOMRF | 0.854167 |
| 9 | HEAD | 0.833333 |
| 10 | SBER | 0.812500 |

## Ridge Target B / H20 TOP10

Статус: **HEALTHY**.

| Место | SECID | Score |
|---:|---|---:|
| 1 | TATN | 0.576022 |
| 2 | LKOH | 0.565021 |
| 3 | SBER | 0.563555 |
| 4 | ROSN | 0.554867 |
| 5 | SIBN | 0.553256 |
| 6 | NVTK | 0.550504 |
| 7 | OZON | 0.547220 |
| 8 | GAZP | 0.545477 |
| 9 | CNRU | 0.544252 |
| 10 | DOMRF | 0.542372 |

### Параметры актуального Ridge

- Версия расчёта: ridge-b-h20-544fe5ddeaf5
- Обучающих строк: 151052
- Обучающий период: 2005-12-21 — 2026-12-03
- Последняя дата созревшей метки: 2026-12-23
- Alpha: 1000.0
- Признаков: 10

## Деградационный мониторинг

### RS: HEALTHY
- Current RS signal has at least ten valid candidates.

### Ridge: HEALTHY
- Current training, data and cross-sectional signal checks are within limits.

### Исторический OOS монитор: HEALTHY
- Trailing historical OOS lift remains positive relative to the frozen RS comparator.
- Research evidence: **COMPLETE**
- Paired OOS dates: 2434

| Fold | Paired dates |
|---|---:|
| wf1 | 549 |
| wf2 | 550 |
| wf3 | 395 |
| wf4 | 410 |
| final_lockbox | 530 |

- final_lockbox is included for historical coverage only. It was previously inspected and is not an untouched independent confirmation sample.

Последний исторический OOS бар: 2026-11-11 (возраст 43 календарных дней).

| Окно | Дат | Ridge lift | RS lift | Разница Ridge − RS |
|---:|---:|---:|---:|---:|
| 63 | 63 | -0.049478 | -0.064113 | 0.014635 |
| 126 | 126 | -0.032284 | -0.036252 | 0.003968 |
| 252 | 252 | 0.011377 | -0.016796 | 0.028173 |

## Ограничения и правила использования

- Ridge при каждом запуске переобучается на всех доступных complete-case Target B метках H20, чей endpoint строго раньше даты сигнала. В будущие метки модель не заглядывает.
- RS и Ridge ранжируют один и тот же complete-case PIT TOP50 срез. Score моделей не смешиваются.
- BLOCKED источник не используется. Проблема Ridge сама по себе не отключает RS.
- DEGRADED означает предупреждение о текущих проверках или свежем OOS-свидетельстве. STALE означает устаревшее историческое свидетельство и само по себе не ухудшает статус текущего сигнала.
- Исторический OOS монитор использует wf1–wf4 и ранее просмотренный final_lockbox для полной исторической диагностики; lockbox не является нетронутым независимым подтверждением.
- Это генератор исследовательских сигналов, не торговая инструкция. Размер позиции, исполнение, комиссии и решение о сделке остаются вне этого инструмента.
