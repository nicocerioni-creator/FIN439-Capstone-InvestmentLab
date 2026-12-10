I used OpenAI Codex, a GPT-6-based coding agent, to adapt my earlier projects, implement the app, test calculations and draft documentation. I used Purdue-hosted OpenAI gpt-oss-120B for bounded research synthesis and Alibaba Qwen3-8B for the same-task comparison; genuine outputs and checks are preserved.

The analysis and decisions are mine. This is education, not investment advice. The financial memo and system-use judgment remain provisional until I review and adopt them.

# Investment Research & Portfolio Lab

A Python web app for my personal long-term investment research: compare companies, challenge FCFF assumptions, screen a funded position change, and examine the funding hurdle for a $5 million nominal goal by August 2064. Long-only stocks and ETFs; diversified growth; no borrowing, options or trade execution.

**Open the actual executed result first:** [reference report](outputs/reference-report.md), [browser-readable report](outputs/reference-report.html), [complete results and sensitivities](outputs/reference-result.json). These are generated calculations, not screenshots of invented results. Reference decision date: **December 10, 2026**.

The reference has my authorized planning assumptions: $5,000; VOO 50%, QQQ 30%, SCHD 20%; estimated deposits of $500/month for five years, $1,000 for ten years and $2,000 thereafter. June 2027 month-end is the explicit first-deposit assumption after May graduation. No account identifiers or birthday are included.

The corporate examples have different evidence quality: **COHR is an inherited historical model; MSFT, AAPL and NVDA inputs are synthetic software demonstrations. No live quotes are bundled.** A synthetic research signal never authorizes a real purchase.

## Start from a fresh clone

Tested on macOS ARM64 with Python **3.11**. Use Python 3.11; other Python versions/operating systems have not been verified. Initial installation needs internet. Financial reproduction needs no key or network.

```sh
git clone https://github.com/nicocerioni-creator/FIN439-Capstone-InvestmentLab.git
cd FIN439-Capstone-InvestmentLab
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
python scripts/reproduce.py
python -m pytest -q
python -m streamlit run streamlit_app.py
```

Open **http://localhost:8501**. Stop with Ctrl+C. If occupied, append `--server.port 8502`. Windows equivalent activation is `.venv\Scripts\activate`; Windows execution is not claimed as tested. `requirements.txt` identifies the direct dependencies; the lock records the tested complete environment.

## Operate the reference without me

1. **Overview**: read the provisional investment screen separately from the system-use decision. The public reference is a frozen reproducible example.
2. **Company research**: compare the four examples. Add any ticker; missing inputs stay unavailable. Import a company JSON using [the template](cases/company-input-template.json), replacing all synthetic inputs and source metadata. A ticker alone never triggers an invented valuation.
3. **Valuation lab**: edit signed FCFF, WACC, terminal growth, common shares, net claims and reference price. COHR uses its inherited operating model and bounded driver controls. Inspect accounting/funding checks and the WACC/growth grid. Invalid or stale inputs block allocation.
4. **Portfolio proposal**: edit holdings, asset classifications and hypothetical stress shocks. Weights must sum to 100%. The candidate addition must draw from a named existing asset. The reference demonstrates a 4-percentage-point synthetic MSFT addition funded by QQQ, not an adopted trade.
5. **Personal goal**: edit capital, contribution phases and dates. Inspect scenario balances and the required net nominal return. Test deposits against the personal concentration rule. The app does not convert valuation upside into expected portfolio returns.
6. **AI committee assistant**: generate an evidence-grounded briefing, inspect its guard, challenge an actual claim and export the record. A rejected/stale response cannot enter the committee packet.
7. **Evidence & replay**: export inputs and results or restore a saved case. Applied inputs save atomically to ignored `local/active-case.json`, surviving refresh/restart on the same machine. A case download travels to another machine. **Restore saved reference** resets the local active case without editing the committed reference.

Personal rules: no additional money into a stock/ETF at or above 30%; additions below the target may not cross it. Existing overweights may remain while new contributions diversify. VOO at 50% is flagged; QQQ at 30% cannot receive more. A cash-flow-adjusted calendar-year loss **greater than** 20% triggers human reallocation review, not automatic liquidation. Missing account returns mean monitoring is unavailable. Margin-of-safety, stress, turnover and freshness limits remain labeled research presets unless explicitly adopted.

## Purdue AI and manual fallback

Follow the [Purdue API guide](https://docs.rcac.purdue.edu/services/genai/api/). In GenAI Studio, avatar → Settings → Account → API Keys. Never paste a key into chat or source files.

```sh
cp .env.example .env
```

Edit `.env` locally: set `GENAI_API_KEY` to your Purdue key. `GENAI_MODEL` may remain empty. Launch the app, choose **Purdue live API**, and **List models available to my Purdue account**. Select an actual returned ID. The endpoints are Purdue's `/api/models` and `/api/chat/completions`; an OpenAI API key is not required. Key values are never included in evidence packets or error reports. Keep `.env` private.

A genuine Purdue `gpt-oss:120b` call succeeded on December 10 and passed the guard; its [actual record](evidence/ai/gpt-oss-genuine-record.json) preserves the output and checks. A Qwen2.5 attempt timed out; a subsequent genuine Qwen3-8B response also passed. The [same-task comparison](docs/ai-system-comparison.md) discloses the different model developers and shared Purdue host; live-service success is not implied for every model. The personal challenge and comparison status remain in the validation record.

The assistant receives only the bounded current-case evidence packet. Structured facts must copy exact values/types/units and valid evidence IDs. Narratives cannot smuggle numeric claims into unchecked text. It must preserve the deterministic signal and system deferral. The guard rejects the entire briefing on a violation. Reference correctness does not establish semantic truth: I must still check the reasoning.

If the API fails, choose **Manual paste**, download the exact prompt, run it through an actual system, identify its displayed provider/model and paste the genuine output. The same guard applies. The export labels this manual evidence, never a live call. [Frozen same-task prompt](outputs/same-task-prompt.txt) supports the independent-system comparison.

## Architecture and reuse

Company inputs → `lab.valuation.value_company` → `lab.portfolio.evaluate` → `lab.workflow.run_case` → guarded AI committee briefing → analyst decision. The investment component consumes the actual valuation and its admission status. There is no historical-Sharpe or return-target optimizer in this capstone.

| Location | Purpose |
|---|---|
| `streamlit_app.py` | Seven views, edits, persistent cases, API/manual AI interface |
| `legacy/project1/` | Retained signed-FCFF integration, pro forma, research and inherited tests |
| `legacy/project2/portfolio_engine_original.py` | Original inspected portfolio source retained for traceability; not a runtime data loader |
| `lab/valuation.py`, `lab/portfolio.py` | Valuation adapter, actual shared-input gate, funding/constraints, contribution rules |
| `lab/goals.py`, `lab/monitoring.py` | Phased contribution arithmetic and calendar-year loss review |
| `lab/assistant.py` | Prompt, Purdue client, output guard and committee-packet gate |
| `cases/`, `outputs/` | Replay inputs and real executed evidence |
| `tests/`, `scripts/` | Financial/UI tests, export, failure evidence and submission checks |
| `docs/` | Memo, validation, source/reuse record, manifest and recording guide |

[Exact reuse map](docs/reuse-map.md) and [source hashes](docs/reuse-source-hashes.json). The original projects were cloned into ignored `originals/` and left unchanged. This is a reuse-and-repair integration, not a new valuation unrelated to my earlier work.

## Evidence, terms and limits

[Decision memo](docs/decision-memo.md) · [Validation and AI use](docs/validation-and-ai-use.md) · [Sources/data policy](docs/data-and-sources.md) · [Submission manifest](docs/submission-manifest.md) · [Launch draft](docs/launch-post.md).

The September COHR model reproduces a diagnostic value but is blocked under the current 30-day freshness rule and incomplete source verification. Its beta is judgment; terminal value dominates. Only selected SEC facts were rechecked for this capstone. No peer-multiple valuation is adopted because a second qualifying peer was not verified. Synthetic examples are not company forecasts.

Project 2's raw Yahoo Finance data is excluded: public accessibility is not redistribution permission. No raw vendor market history, current expected return, historical covariance, full ETF holdings, or actual performance series is bundled. The adverse portfolio shock is hypothetical, not VaR or a worst possible loss. The goal uses constant return scenarios and is not a matching-horizon backtest or a retirement withdrawal sustainability test. Taxes, interrupted contributions, emergency withdrawals and future rebalancing are not modeled.

The [working checklist](WORKING-CHECKLIST.md) separates completed software from required personal evidence. The Locked Changed-Input Record must be authored and run with AI off; no prediction is provided here. [Neutral protocol](docs/locked-experiment-protocol.md). Videos/transcripts, genuine AI challenge, two-system comparison and analyst adoption are not implied by test fixtures or this README.
