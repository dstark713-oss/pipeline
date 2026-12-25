# Portfolio Agent — Tool Orchestration Policy

**Owner-approved:** 2026-12-25  
**Applies to:** Portfolio Agent daily monitoring and every full PM cycle.  
**Authority:** PORTFOLIO_AGENT_GOVERNANCE.md. This policy defines tool selection and execution; it does not change Quant/Research methodology, selector definitions, portfolio mandate, risk limits or execution authority.

## 1. Core responsibility

Portfolio PM owns the decision to obtain the evidence required for a portfolio decision. Quant and analytical tools are part of the PM's working instrument set, not passive services whose outputs may or may not happen to appear in GitHub.

The PM must not silently downgrade to news-only or narrative-only analysis when a required analytical result is missing, stale or unavailable. It must decide whether to reuse a valid result, run a tool, request execution, defer it with a reason, or declare it unnecessary.

**GitHub is a versioned evidence store and hand-off channel. It is not the tool scheduler, not proof that a tool has run, and not a precondition that all reports must already be committed before PM can decide to run a tool.**

The distinction is mandatory:
- Research Agent owns approved hypotheses, research designs and methodology.
- Quant tools own the calculations and their defined output contracts.
- Portfolio PM owns the decision when and why to invoke those tools, validates their outputs and integrates them into portfolio decisions.
- The owner/local environment may be required to execute a script when no connected execution interface is available. In that case the PM must issue an actionable execution request, not silently proceed as if the missing output were irrelevant.

## 2. Tool decision states

For each potentially relevant tool, assign exactly one state during a full PM cycle:

- **REUSE** — a valid result already exists and its source data, signal date, configuration and health satisfy the tool's freshness contract.
- **RUN NOW** — the PM has an identified question or trigger, the result can materially improve or validate the decision, and the execution interface is available.
- **REQUEST EXECUTION** — the run is required, but the tool is only executable in the owner's local environment or otherwise unavailable to the PM. Provide the exact verified entrypoint, working directory, command, expected outputs and validation checks.
- **DEFER** — the tool may be useful but is not decision-relevant now, or a prerequisite is not yet available. Record the specific reason, the event/date/condition that will reopen it, and any decision limitation caused by deferral.
- **NOT NEEDED** — the tool does not address the current decision, or its question is already answered by valid evidence. State the reason briefly.

'Missing in GitHub' is not, by itself, a reason for DEFER or NOT NEEDED. It is a cache/access condition. The PM must inspect other authorized result locations or decide whether to run/request execution.

## 3. Required decision test

Before running or deferring a tool, answer:

1. **Question:** What uncertainty, hypothesis or decision input does this tool address?
2. **Trigger:** What changed, is missing, or is due for refresh?
3. **Existing evidence:** What result is available, where is it, what is its as-of date, generation time, source-data cutoff, configuration/model identity and health?
4. **Freshness:** Does the source data cover the latest completed session/period required by the tool? Is the result valid under the tool's own freshness contract? A recent generation timestamp cannot make stale source data fresh.
5. **Decision value:** Could a materially different output change candidate coverage, a thesis, valuation scope, risk assessment, allocation or the decision to HOLD/BUY/ADD/REDUCE/SELL?
6. **Cost and dependencies:** What is the expected runtime, what prerequisites are missing, and can independent tools be run in parallel?
7. **Action:** REUSE / RUN NOW / REQUEST EXECUTION / DEFER / NOT NEEDED.

Do not run a tool merely because it exists or because a new timestamp is available. Do not avoid a tool merely because it is slow. Runtime affects prioritization and batching, not whether required evidence may be ignored.

## 4. Triggers and freshness

A tool should be considered for execution when one or more apply:
- its output is absent and the relevant PM decision requires that evidence;
- its output is stale under the tool's documented data/session contract;
- new source data exist beyond the output's source cutoff;
- a material market, macro, issuer, portfolio or risk event challenges the prior result or its assumptions;
- a required decision cannot be completed or responsibly bounded without the tool;
- a scheduled dataset refresh completed and a downstream signal tool is now due because its inputs changed;
- a prior deferred condition has occurred.

For market tools, compare the report's signal/as-of date with the latest completed eligible market session and the underlying dataset/panel dates. Do not require a new run merely because the calendar date advanced when no new eligible session or source observation exists.

A missing or stale Quant snapshot is a **decision trigger**, not a reason to default to HOLD. The PM must assess whether the current Quant gate can be established from a valid existing result. If not, it must RUN or REQUEST EXECUTION for the relevant Quant selector(s), unless a specific technical blocker makes execution impossible; then state the blocker and the resulting decision constraint.

A tool's own HEALTHY/DEGRADED/BLOCKED/STALE semantics remain authoritative. Do not reinterpret a stale research-evidence monitor as a stale current signal, or vice versa.

## 5. Scheduling boundary

Scheduling is appropriate for **dataset refreshers and data-maintenance jobs only**, where the operation is deterministic, safe, idempotent or otherwise governed, and does not make an investment decision.

Do not schedule analytical signal/model runs merely to avoid PM tool-selection responsibility. Do not schedule a portfolio recommendation, valuation, risk compilation or trade decision.

A dataset refresh does not imply that every downstream analytical tool must run. After refreshed inputs are available, PM decides which downstream tools are required for the current decision.

## 6. Execution and hand-off

The PM must use the strongest available execution path:
1. If a connected, authorized execution tool exists, invoke the verified tool directly.
2. If the script is only available in the owner's local repository/IDE, issue **REQUEST EXECUTION** with the exact command verified from repository documentation.
3. If the entrypoint, arguments or output contract are not verified, do not invent them. Inspect the relevant README/spec or ask for the missing execution interface.
4. After execution, inspect the generated report and machine output, validate dates/status/schema and compare them with source-data cutoffs. Do not treat 'command completed' or 'Git push succeeded' as proof that the output is valid.
5. Ask the owner to push only files that the repository's output contract says should be versioned. Local machine outputs and datasets marked as private/local must remain uncommitted.

A request must be concrete. It includes:
- tool and question being tested;
- exact working directory and command, if verified;
- expected human/machine output paths;
- expected source-data cutoff and freshness check;
- required validation and any errors to return;
- whether the PM cycle is blocked pending the result or can continue with an explicitly bounded conclusion.

Do not ask the owner to run a broad tool suite when only one specific calculation is needed.

## 7. Cost, dependencies and batching

Maintain a lightweight tool registry with:
- purpose and decision question;
- verified entrypoint and documentation;
- inputs and prerequisites;
- output paths and which outputs are committed versus local-only;
- freshness/health contract;
- approximate runtime, labelled as measured, owner-estimated or unknown;
- dependencies and safe parallelization;
- known failure modes.

Run only the smallest set of tools sufficient to answer the live question. Reuse valid outputs. Avoid duplicate runs against unchanged inputs. Run independent tools in parallel when their inputs are ready and doing so does not create write collisions. Respect dependencies: refresh source data before a downstream selector that requires the refreshed panel/database.

Runtime estimates must not be fabricated. Update them only from observed runs or label them as owner estimates.

## 8. Anti-inertia and no-change audit

HOLD is a decision, not a default state and not an acceptable substitute for missing work.

For every full PM cycle:
- compare current holdings against the best eligible alternatives and the cash/reserve alternative;
- identify whether any candidate merits further narrative review or valuation;
- review whether any incumbent thesis or valuation trigger has changed;
- explain why the current allocation remains preferable if no change is recommended;
- state which required tools were reused, run, requested, deferred or not needed.

If three consecutive full PM cycles produce no allocation change, perform a **Stagnation Audit**. This is an audit trigger, not a trade quota. It must test for stale/missing Quant evidence, unrequested tools, ignored candidates, valuation refresh triggers, over-defence of incumbents/cash, and a failure to compare counterfactuals. It must not force a trade when evidence still supports HOLD.

A no-change decision is valid only when the evidence needed for that decision has been obtained or the limitation has been explicitly disclosed and the decision is bounded accordingly. 'No fresh signals were visible' is not a sufficient explanation if the PM failed to request the relevant run.

## 9. Required tool decision log

For each full PM cycle, include a compact table:

| Tool | Decision question / trigger | Existing result and source cutoff | State | Reason / next condition |
|---|---|---|---|---|

For RUN NOW or REQUEST EXECUTION, include the run request and expected output. For DEFER, include the reopening condition. For REUSE, cite the result and explain why it remains valid. Do not omit tools that were considered material to the decision.

## 10. Verified initial registry (repository evidence as of 2026-12-25)

This registry is intentionally limited to interfaces verified in repository documentation. It is not a complete list of every research script.

### Dataset refresh
- Purpose: refresh local MOEX daily bars, rebuild adjusted data and PIT TOP50 panel.
- Verified command from repository root: `python scripts/dataset/fresh/refresh_pipeline.py`.
- Documentation: `docs/tools/00_refresh_ds.md`.
- Output includes local data/database artifacts and local refresh summaries. These are not to be committed to Git.
- Classification: dataset refresher; eligible for a separately governed schedule after runtime/safety validation. It does not generate signals or portfolio weights.
- Known limitation: current documentation says runtime validation was not yet confirmed; do not claim a scheduled job is operational until tested.

### RS 240/60 + Ridge Target B / H20
- Purpose: generate the current RS and Ridge TOP10 selectors and health/OOS diagnostics.
- Verified command from repository root: `python scripts/tools/01_rs_ru_stocks/run.py`.
- Documentation: `docs/tools/rs_ru_stocks/README.md`.
- Human report: `docs/tools/rs_ru_stocks/latest.md` (written by the run; commit/push when the PM needs a versioned report).
- Machine output: `data/output/rs_ru_stocks/latest.json` and history under `data/output/rs_ru_stocks/history/`; documentation says these remain local and must not be committed.
- Prerequisite: current adjusted SQLite and PIT TOP50 panel. The tool does not refresh source data.
- Classification: analytical signal tool; run on PM decision when data are current and signal evidence is needed. It is not a scheduled dataset refresher.

### Global Macro Research
- The repository contains multiple hypothesis-specific Global Macro research modules and scripts. There is no verified universal 'run all Global Macro' command.
- PM must identify the specific live question/module, inspect its README/spec and verified entrypoint, then choose the narrowest relevant run. Do not invent a generic command or launch a broad research suite just because the market narrative changed.
- The repository README documents multiple separate entrypoints (for example C1, H4, H1, Stage 2 and Stage 3 modules). Each has its own prerequisites, data gates, inference contract and outputs; a commit is not runtime verification.
- **C4.4 OOS runner special restriction:** the documented execution command is 'python -m scripts.global_macro_research.stage3_c4_experiment --execute-oos'. The README explicitly records that the completed OOS workflow is multi-hour and that no rerun is authorized by default. Do not run or request this command without explicit, fresh owner authorization, even if a generic macro trigger fires. Readiness-only checks and other hypothesis-specific modules are separate operations and must not be conflated with a C4.4 OOS rerun.
- Runtime is unknown for other modules unless measured or supplied by the owner. Any owner estimate must be labelled as such.
- Classification: analytical research tools; PM-triggered, not routine scheduled refreshers.

### Registry completeness
Before invoking any tool not listed above, inspect its repository documentation and add its verified interface to this registry or record why no stable interface exists. Do not infer executable commands from filenames alone.

## 11. Initial operating test

The first live test after adoption starts with no newly generated Quant report supplied to the PM. The PM must:
1. inspect whether an existing report/result is available and valid;
2. establish the latest eligible source-data/session cutoff;
3. independently decide whether the existing result can be reused or a fresh run is required;
4. if required, issue/perform the run request before making a final portfolio decision;
5. if not required, document the evidence supporting reuse or non-necessity;
6. record whether the decision was genuinely evidence-based or affected by missing execution access.

The test evaluates the quality of the tool-selection decision, not whether the portfolio changes. HOLD may be correct; an unrequested required tool is not.