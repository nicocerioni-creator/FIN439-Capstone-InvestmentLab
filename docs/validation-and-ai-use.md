# Validation and AI-use record — current ten-company app

**Prepared:** December 10, 2026. I used Codex to assist the engineering and preparation of this record. These tests and examples are separate from my AI-off prediction and experiment. My [decision memo](decision-memo.md) contains proposed judgments I still need to adopt or revise.

## Reproduce the current evidence

```sh
python -m pytest -q
python scripts/reproduce_library.py
```

The full local suite reports **91 passed** on macOS ARM64 / Python 3.11. The ten-company engineering example is in [cases/library-review.json](../cases/library-review.json); its [visible executed report](../outputs/library/report.md), [complete results](../outputs/library/result.json), [input/source hashes](../outputs/library/run.json) and [cross-component test](../outputs/library/cross-component-test.json) are generated from the actual current engines. It reproduces the allocation discussed in chat; this does not establish personal adoption or an AI-off experiment.

The former synthetic reference is preserved in `cases/reference.json` and its original `outputs/` files. Its older test counts, model responses and clean-clone checks do not substitute for current-version evidence. Its prior narrative remains in Git history before the current documentation update.

## Sources and model boundaries

[The library manifest](../cases/sp500-universe.json) lists ten selected large operating companies. Each company JSON in `cases/universe/` has three eligible annual filing references, three financial periods, per-field sources and classifications, forecast assumptions and actual preparation timestamps. Issuer-hosted copies are distinguished from canonical SEC links. Derived sums and normalized debt/equity/share mappings are labeled. Missing fields are not automatically filled with zero.

October 30 closes come from Yahoo's keyless chart endpoint. Each observation retains its session date, closing timestamp, retrieval UTC, source URL and split-basis caution. December 1 closes are separate comparisons. Historical adjusted-price statistics have their own period and retrieval provenance; they do not feed an expected-return estimate. Data was retrieved after the cutoff, so vintage-safe or ex-ante performance is not established.

The aggregate forecasts use annual accounts without interim 10-Q bridges. Rolling twelve-month forecasts hold debt and several balances fixed, treat cash/investments as excess and require analyst review of operating cash and other claims. Default growth is bounded historical CAGR; margin, D&A and capex ratios average three annual observations. WACC, terminal growth and portfolio limits are explicit presets. Normalized tax, dilution, acquisitions and sustainable reinvestment remain substantive limitations. See [data and sources](data-and-sources.md) and each company's in-app Sources & methodology.

## Executed checks

| Check | Observed behavior |
|---|---|
| Sourced library | All ten companies have three annual periods and three eligible filing references. Historical inputs have a unique corresponding source record and matching value. All three opening balance sheets reconcile within disclosed rounding tolerance. |
| Forecast accounting | All ten baseline forecasts reconcile and pass nonnegative-cash/noncurrent-asset checks. Signed FCFF is preserved. Invalid perpetuities or unsustainable terminal FCFF reject. |
| Corporate-to-portfolio dependency | Company value and validity feed additions screening and scenario calculations. A higher discount rate changes the actual valuation and portfolio scenario in the automated test. No earlier successful result is substituted after an invalid assumption. |
| Shared-input failure | The reproducible engineering test sets NVDA terminal growth equal to WACC. The valuation becomes unavailable, the portfolio addition is BLOCKED, and scenario value becomes unavailable. This demonstrates failure propagation between components. |
| Allocation | Long-only weights total 100%; buys are funded by sales/cash. The discussed NVDA/GOOGL example has zero net trade cash flow and 20% one-way turnover. |
| Price explanation | The actual portfolio UI displays October close, calculated DCF and maximum buy price. Tests cover above-value prices, a below-value price failing a positive buffer, and a price meeting the rule. |
| Held-out comparison | Changing December prices changes neither historical valuations nor historical input hashes/AI packets. The date and test sentinel cannot enter the packet. |
| Persistence | Forecast edits survive a new session. Reset persists. Immutable financial facts reload from the library, and removed custom companies cannot re-enter through saved state. |
| UI | Both pages, all ten companies, financial summaries and source views render. Actual invalid forecast submissions block additions. No optional company upload control is present. |
| AI guard | Schema, references, exact value/type/unit copies, current hash and screen signal are checked. Malformed, contradictory, stale or unsupported output is rejected. Restored output is revalidated before display. Human challenge remains required. |
| API/key handling | Mocked failures cover missing keys, invalid replies and service errors. Actual model listing and a genuine live Purdue review also succeeded through the new app controls. Session keys remain outside saved workspaces and exported evidence. |

## Generative AI and personal validation

Current pipeline: `lab/library_analysis.py:packet` → `lab/assistant.py:build_prompt` → `call_purdue` → `validate_output`; display/readiness in `lab/portfolio_ui.py:_ai_panel`. The generative task is a grounded supporting case, countercase and questions for review. Deterministic formulas compute values and screens. The AI cannot override them.

A real gpt-oss:120b interaction through Help & AI and the portfolio review controls passed its guard; its complete local record is `local/library-ai-ui-check.json`. This is a technical live check, not my substantive challenge. The guard validates exact copies and references, not semantic correctness, source sufficiency, causal claims or suitability.

Current same-task comparison artifacts are in `evidence/ai/library-comparison/`, when available: exact shared prompt, packet, raw responses, provider/model names, timestamps and guard results. [Comparison status](ai-system-comparison.md) distinguishes actual returned responses from failures. OpenAI gpt-oss and Alibaba Qwen are different model families with shared Purdue hosting. Neither gets the other's answer. Exact backend builds and statistical independence are not established.

**Personal AI challenge and comparison disposition: pending.** I still need to identify an actual material claim, check it against sources/calculations and record my own acceptance, qualification, correction or rejection. Codex's technical checks do not substitute for this.

## Locked Changed-Input Record

I supplied my original NVDA prediction in chat. It was mechanically preserved verbatim and published before any designated run at commit `feb74f413d227f38b51e0dffcd7bc9667c96470b`. [Original user record](https://github.com/nicocerioni-creator/FIN439-Capstone-InvestmentLab/blob/feb74f413d227f38b51e0dffcd7bc9667c96470b/evidence/locked/nvda-user-prediction-20261211T004646Z.txt). It proposes revenue growth of 20% to 30% and operating margin of displayed 58.97% to 55%. The original prediction has not been evaluated or revised by Codex. I explicitly attested that I selected and wrote the prediction independently with AI off, and I elected to keep both changes as a combined scenario. My exact attestation is recorded separately in `evidence/locked/nvda-user-attestation-20261211.json`. Codex prepared the specified input file and a mechanical launcher without executing the designated scenario. No designated experiment has been executed; earlier locked files remain untouched. The [neutral protocol](locked-experiment-protocol.md) provides current-baseline mechanics. A human prediction must be committed and publicly verified before execution, with AI off for selection, prediction and the run. Afterward I must preserve actual before/after results and my own reconciliation of numerical and decision effects. A no-change decision still needs financial explanation.

## AI disclosure and remaining evidence

Codex assisted reuse inspection, development, financial source mapping, tests, interface revision and draft documentation. Purdue models provide research synthesis through the documented API. Prompt, model, response and actual timestamp are preserved for genuine interactions; unsupported personal reflections, experiments or endorsements are not supplied by AI.

Current app execution and tests are verified locally. A fresh installation of the final published revision still needs a current record; older cold-clone checks concern archived commits. User adoption of judgments, the personal locked record, AI challenge, recordings, corrected transcripts and Brightspace receipt remain outstanding. No submission-complete claim is made.

## Current-version clean-clone result

Executed December 10, 2026, **23:14:21–23:15:03 UTC** against published commit `abf7f3d9dcf867a768ca9fa9718c5ea147bbe933`. A fresh anonymous GitHub clone and new virtual environment installed the locked dependencies without copying a local key. The full suite returned **89 passed in 23.14s**. `scripts/reproduce_library.py` exactly reproduced the committed current-library results; health and HTTP root both returned 200. [Machine-readable record](../outputs/library/cold-start.json); [actual command log](../outputs/library/cold-start-log.txt).

This reused the same macOS 15.7.3 ARM64 host, preinstalled Python 3.11.7, network and download caches. It was not a fresh OS/container and does not verify Windows/Linux. Later additions of this documentation and run record are not misrepresented as the earlier tested source commit. Personal evidence, judgments and recordings remain pending.

## User-selected margin rule revision

After clarification, I explicitly selected a −50% minimum margin of safety, permitting prices up to 150% of DCF value. The UI, validation bounds, saved workspace, future experiment baseline and current example now use that rule. Additional tests cover passing and failing premiums, the exact ceiling, unchanged nonnegative bounds on other policy ratios and persistence of user edits. Earlier AI-comparison and clean-clone records remain evidence for their named pre-change input/source snapshots; their historical hashes are not overwritten. A policy change invalidates previous AI readiness.

## My completed locked run and original reconciliation

My original prediction was published at commit `feb74f413d227f38b51e0dffcd7bc9667c96470b` on December 10 at 19:47:10 Eastern. My preparation snapshot was `293d17c6824fafb87c70f0f146e5637699c06024`. My runner verified the unchanged published prediction before executing at December 11, 01:18:05 UTC (December 10, 20:18:05 Eastern). My original reconciliation was saved afterward. These actual times are preserved; this does not establish an on-time Brightspace submission.

My [actual run files](../evidence/locked/nvda-combined-actual-run/) and unchanged original explanation are preserved. A [separate AI-assisted post-run addendum](locked-record-addendum.md) identifies arithmetic/terminology corrections for my review. NVDA DCF value rose from $117.6993 to $153.8604, its −50% margin check changed from fail to pass, and the portfolio screen remained REVIEW because GOOGL still fails. Both input changes are disclosed as a combined scenario. I distinguish calculation correctness, my own qualitative recommendation and the portfolio screen.

I authorized later AI review only after completing and saving my initial reconciliation. The original prediction and reconciliation are not overwritten by that assistance. My user attestation and published bytes support the recorded sequence; they do not independently prove AI was off or establish full-credit eligibility for a combined scenario. My final judgment adoption, personal AI challenge and recording/submission evidence remain outstanding.

## My adopted post-run disposition

I acknowledged mistakes in my estimated figures and explicitly instructed that my original figures and wording remain unchanged to maintain the integrity of the locked record. My original prediction, reconciliation and run audit were hash-checked and preserved unchanged. I keep my NVDA buy recommendation and recommend REVISE before live system use: the app is useful for research and learning finance but is not ready for decision use. My exact later statement is in [my final disposition record](../evidence/locked/nvda-final-disposition-20261211.json). I distinguish my conditional judgment from the still-below-market DCF value and the overall portfolio's unchanged REVIEW label. My personal AI-output check and video/submission evidence remain outstanding.

## My personal AI-output comparison

I personally compared the actual Qwen Apple price claim ($399.81) with the packet's AAPL.price ($344.63) and identified the discrepancy. My exact observation is preserved in [my output-check record](my-ai-output-check.md). The later $55.18 arithmetic refinement and cross-company attribution checks are labeled as subsequent Codex assistance. My formal disposition and reasoning are still to be recorded; my initial observation is not replaced with an AI-authored personal judgment.

## My final personal AI-output disposition

I reject Qwen’s incorrect AAPL price claim because it conflicts with the evidence packet I personally checked. I separately believe the app’s Apple DCF estimate is too conservative. I confirmed that distinction after AI-assisted clarification of historical quote versus modeled value. My original comparison, later statements and assistance boundary are preserved in [my AI-output check](my-ai-output-check.md). This completes my recorded personal challenge of a genuine AI output; it does not independently validate a new Apple valuation or complete video/submission requirements.
