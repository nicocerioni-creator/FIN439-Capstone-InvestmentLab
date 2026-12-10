# Validation and AI-use record

**Reference date:** December 10, 2026. **Analyst:** Nicolas Cerioni. Software checks below are AI-assisted engineering evidence, not my personal locked prediction or an AI-off run. The [memo](decision-memo.md) remains provisional pending my adoption.

## Deterministic reference and provenance

The exact reference is [cases/reference.json](../cases/reference.json). [Executed results](../outputs/reference-result.json), [visible report](../outputs/reference-report.md) and [cross-component failure evidence](../outputs/cross-component-tests.json) were produced by actual Python runs. The source-data boundary and licensing exclusions are in [data-and-sources.md](data-and-sources.md); precise reuse is in [reuse-map.md](reuse-map.md).

Observed reference: synthetic MSFT value $210.262068/share, margin of safety 23.9045%; a 4-point addition from QQQ yields QQQ 26%, MSFT 4%, VOO 50%, SCHD 20%. One-way turnover is 4%. Hypothetical portfolio loss is 33% before and after. VOO remains an allowed existing overweight; VOO and QQQ cannot receive additional money at the starting weights. This is a demonstration, not an adopted stock purchase.

COHR reproduces $75.602258/share and negative first-year FCFF. Stale September input dates and incomplete source verification block allocation; a computed number is not an admitted input. Goal arithmetic yields 446 deposits totaling $682,000 and a 10.468483% annual net nominal hurdle for the nominal target. Future raises are assumptions. No historical backtest or withdrawal-sustainability conclusion is claimed.

## Commands and observed checks

Executed in a new project virtual environment on macOS ARM64, Python 3.11, with existing host tools/network and package download caches. This is distinct from the later cold-clone evidence. Direct and complete dependencies are pinned.

```sh
python -m pytest -q tests legacy/project1/test_engine.py
python scripts/reproduce.py
python scripts/cross_component_evidence.py
```

The completed local suite reports **55 passed**. Six checks are retained Project 1 tests; capstone checks exercise the actual new pipeline and UI. No original Project 2 pass count is claimed as newly run here.

| Risk / test | Observed behavior |
|---|---|
| Signed FCFF / known value | Five signed 100 payments plus a zero-growth terminal perpetuity at 10% equal EV 1,000. Changing the first 100 to −100 lowers EV by 200/1.1; negative cash is preserved. Official inherited training answers reconcile. |
| Invalid valuation assumptions | Empty/nonfinite/boolean paths, nonpositive terminal FCFF, bad discount times and growth ≥ WACC reject. No silent clipping. |
| Bridge and identity | Common equity × shares plus net claims reconstructs EV. Inherited COHR CFO/operating-FCFF and statement articulation checks pass in the base. |
| Sensitivity | Nine-cell company grids respond to WACC/growth; higher WACC reduces value, higher terminal growth raises value over tested valid domains. High terminal dependence is visible. |
| Actual corporate → investment flow | A disclosed synthetic high-price fixture moves the actual margin screen from research eligible to WATCH / DO NOT ADD; the investment result records the consumed valuation. |
| Shared input failure | Missing shares, stale price, future availability, invalid growth, ticker mismatch and unverified provenance each block the affected allocation. |
| Real inherited funding failure | A synthetic test of the inherited permitted growth stress produces an actual cash-floor failure. It cannot produce an eligible investment. |
| Policy distinction | Research presets remain identified. Promoting them to an analyst mandate without confirmation rejects. Personal contribution target is separately identified as adopted. |
| Funding and weights | QQQ explicitly funds the reference addition; weights sum to 100%. An insufficient donor blocks; invalid sums reject. One-way turnover follows the inherited half-absolute-change formula. |
| Concentration contributions | New money into VOO 50% or QQQ exactly 30% blocks. A below-cap asset may receive a deposit only if its resulting weight stays at/below cap. Existing VOO can dilute through other additions; no forced sale. |
| Selection objective | The code evaluates a user-specified proposal; no Sharpe/return-target optimizer or global-feasibility claim is exposed. |
| Missing data | An unknown ticker stays unavailable. Missing positive-weight stress assumptions raise a visible error rather than zero fill. |
| Goal arithmetic | Zero-return funding identity, exact phase boundaries/month-end deposits, excluded post-goal deposit and target reconstruction from solved hurdle pass. |
| Calendar-year loss | Missing account returns remain unavailable; raw balances are not accepted as performance. Adjusted loss >20% triggers review; exactly 20% does not. Non-January/gapped months reject. |
| Case replay | Atomic JSON save/read preserves input hash and deterministic output. Repeated runs do not mutate inputs. UI reference restore replaces edited assumptions and recomputes. |
| AI guard | Synthetic valid fixture passes; missing fields, unsupported IDs, wrong numbers/units/types, changed signal, stale hash, approval, numeric narrative, empty risk case, malformed/duplicate/nonfinite JSON reject the whole briefing. |
| AI/API failure | Missing credential avoids any network call. Synthetic transports exercise timeout, HTTP 401, null and malformed response handling. These are mocked failures, not live service results. |
| Load-bearing AI gate | Rejected/stale briefs keep the committee packet incomplete; a guarded brief still needs an actual human challenge. A valid brief cannot clear a failed financial screen. |
| Real Streamlit UI | Seven screens render; a real form submission with invalid WACC/growth visibly blocks the portfolio; missing-key UI displays an error; saved-reference restore recomputes. |

The first UI pytest attempt had **50 passing calculations/guard checks and four test-setup errors** because Streamlit resolved a relative app path against the test directory. The harness was corrected to an absolute repository path. The subsequent complete suite passed; later committee-gate coverage brought it to 55. This was a test-path defect, not an invented passing run.

## Cross-component contradiction/shared-input test

Actual executed cases are in [cross-component-tests.json](../outputs/cross-component-tests.json). These are explicitly synthetic engineering fixtures, separate from the locked record.

| Input/contradiction | Expected | Actual | Investment effect |
|---|---|---|---|
| Synthetic MSFT price dated 2020 while decision is Dec 10, 2026 | Stale shared evidence blocks | `BLOCKED`, admission false | Baseline research eligibility removed; no real-trade conclusion |
| Terminal growth equals WACC | Invalid perpetuity blocks | `BLOCKED`, unavailable valuation | Allocation cannot treat an invalid valuation as valid |
| Company record says NVDA while proposal/evidence key says MSFT | Shared identity conflict blocks | `BLOCKED`, admission false | Components cannot agree by silently sharing the wrong company |

Portfolio diagnostics may remain visible for a blocked proposal; they are explicitly not an approved allocation. No earlier successful valuation is silently substituted.

## Load-bearing generative AI

File/functions: **`lab/assistant.py` — `evidence_packet`, `build_prompt`, `call_purdue`, `validate_output`, `committee_status`**; interface: `streamlit_app.py`, AI committee assistant view. The assistant's meaningful task is a grounded bull/bear synthesis and committee questions that deterministic valuation formulas do not provide. Its result changes committee-packet readiness, not the underlying arithmetic.

The prompt contains current case hash, company values/dates/classifications, funding/portfolio outputs, personal rules and goal hurdle. The [exact frozen prompt](../outputs/same-task-prompt.txt) and [packet](../outputs/ai-evidence-packet.json) are generated by the pipeline. No credential enters that packet.

The guard checks schema, valid references, exact value/type/unit copies, case identity and unchanged investment signal. Numerical prose is prohibited so numeric claims go through typed fact checks. The full response is rejected on error; no “best effort” acceptance. The guard cannot establish semantic truth, detect every qualitative hallucination, or independently verify an uploaded source. Human challenge is mandatory; model agreement is not validation.

**Genuine interaction status:** no genuine Purdue or manually pasted model output has yet been preserved in this record. An API client and synthetic test fixture are not proof of a real model call. A genuine personal challenge/correction remains absent. Until that evidence is recorded, the system stays deferred and its committee packet incomplete.

## Two independent systems on the same task

The neutral question, identical full packet and output contract are frozen in `outputs/same-task-prompt.txt`. The comparison has not yet been performed. No second provider, model, response or result is fabricated. A real Purdue output may supply one side; the other must be a genuinely independent system/provider, with the exact same prompt. The record must retain displayed model/provider/date, genuine raw outputs and verification of material claims against calculations/sources, including my disposition. Two outputs agreeing is not independent financial evidence.

## Locked Changed-Input Record

**Incomplete:** I have not supplied a new capstone AI-off prediction, immutable published prediction receipt or actual AI-off before/after output. The older Project 2 record is not relabeled as a capstone record. Codex has not selected or developed my prediction or run a designated personal scenario. The [neutral protocol](locked-experiment-protocol.md) and generic runner provide mechanics only. Expected and actual investment/allocation effects, including a supported explanation of no change, must be documented after my genuine run.

## Material development AI uses

| Date / AI | Work | Verification and limits |
|---|---|---|
| Dec 10, 2026 / OpenAI Codex, GPT-6-based coding agent; exact internal serving build not exposed | Inspected selected source, data manifests, dependencies, tests and documents in both projects; proposed the Python integration; implemented adapters, interface, tests and draft documents | Source hashes, exact reuse map, actual calculations and tests. Original clones unchanged. UI/architecture decisions are AI-assisted, not claimed unaided. |
| Dec 10 / Codex | Goal arithmetic, contribution rule and portfolio/data failures | Nicolas corrected the goal horizon, supplied funding schedule and adopted the contribution rule; deterministic known answers and boundary tests verify the implementation. His financial judgments and final adoption are not inferred from software tests. |
| Dec 10 / Codex | Source review and historical-return context | Selected COHR SEC facts were checked. Current multi-company market evidence remains incomplete. No claim of complete financial-source verification or historical strategy validation. |

What AI did well: organized the cross-component dependency, retained signed cash flows and made failure behavior observable. Limitations: draft wording and implementation still require my understanding; code generation cannot supply my prediction, authentic personal challenge, investment judgment, actual videos or provider-independent evidence. The separate [working checklist](../WORKING-CHECKLIST.md) records completion status.
