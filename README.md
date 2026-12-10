I used OpenAI Codex to assist development, source mapping and testing, and Purdue-hosted gpt-oss:120b for guarded research review.

The analysis and decisions are mine. This is education, not investment advice.

# Investment Lab

A two-page Streamlit app for researching **ten selected S&P 500 operating companies** and testing a hypothetical portfolio allocation. There is **no optional company download or upload**.

The bundled companies are Apple, NVIDIA, Microsoft, Alphabet, Amazon, Broadcom, Meta, Eli Lilly, Tesla and Micron. Each has three annual periods from eligible SEC 10-Ks, source links, editable aggregate three-statement forecasts, DCF and reverse DCF. Financial models work offline. Purdue AI provides a guarded research review when connected.

## Start the app

On this computer, open **http://localhost:8501** while the server is running.

For another installation, obtain this project folder and install Python 3.11 from [python.org](https://www.python.org/downloads/). In a terminal opened in the folder:

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
python -m streamlit run streamlit_app.py
```

On Windows, create the environment with `py -3.11 -m venv .venv` and activate with `.venv\Scripts\activate`. macOS ARM64 / Python 3.11 is tested; Windows is not yet verified. Initial installation requires internet. Bundled financial calculations and prices need no account, API key or live SEC access.

## Use it

1. **Portfolio:** open Starting portfolio and scenario settings to enter current holdings, capital, horizon and risk limits. Edit target percentages and click Analyze allocation. Percentages must total 100; CASH holds any uninvested balance. Buy/sell dollar amounts are simulated. The selected minimum margin of safety is −50%, allowing a price up to 150% of calculated DCF value; the screen shows the actual price and ceiling for each stock addition.
2. **Company research:** choose a company from the dropdown. Change growth, margins, WACC, terminal growth or reinvestment inputs and click Recalculate & save. Historical financials and Sources & methodology show the reported figures and their mappings. There is no arbitrary-ticker import.
3. **Help & AI:** open [Purdue GenAI Studio](https://genai.rcac.purdue.edu/), obtain your API key under Settings → Account → API Keys, paste it into the password field, connect and choose a returned model. Then use Purdue AI research review on Portfolio. A private `GENAI_API_KEY` in `.env` also works. Keys stay out of saved workspaces and evidence exports; never commit `.env`.

Edits save to ignored `local/investment-workspace.json` on the same computer. Historical facts reload from the bundled library; explicitly authored forecast changes persist. Reset this forecast restores the selected company's defaults. The AI's exact prompt, response, time, model and validation are retained with the saved workspace. Input changes invalidate previous AI reviews.

## Dates, sources and model limits

- **Historical cutoff:** October 30, 2026 regular-session close. The three selected annual filings must have been available by that date. The app uses annual accounts only, without subsequently published annual filings or an interim quarterly bridge.
- **Later comparison:** December 1, 2026 closing price. This is shown separately and is excluded from DCF, reverse DCF and the historical AI packet.
- **Financials:** SEC 10-Ks, including issuer-hosted copies when automated SEC retrieval fails. Per-input records distinguish reported facts from sums, share-class aggregation and normalized mappings. Financials are USD millions; shares are millions. Full audited statements remain in the linked reports.
- **Prices:** keyless Yahoo Finance chart data. Each quote records its observation date, regular-session timestamp, source URL and actual retrieval time. Historical returns use a separate adjusted-price series ending at the cutoff.
- **Forecasts:** teaching presets are clearly distinct from SEC facts. Forecast years are rolling twelve-month scenarios from the valuation date. Debt and several other balances stay fixed. DCF requires sustainable positive terminal FCFF, WACC above terminal growth and review of funding checks. Reverse DCF solves implied revenue growth under the other chosen assumptions; a solution is not guaranteed.
- **Portfolio scenario:** stocks reach the model's current intrinsic value at the chosen horizon; ETF returns are explicit assumptions, initially 7%; cash earns zero. This is not a return forecast. It excludes stock dividends, taxes, fees and additional contributions. Historical returns and later observed price returns are separate.
- **Scope:** ordinary operating companies only. Banks, insurers, REITs, lenders, funds and other financial businesses require different models and cannot be added. VOO, QQQ and SCHD are portfolio holdings, not companies valued by this DCF. ETF look-through exposure is not calculated.
- **Timing honesty:** this library was assembled retrospectively after December 1. It does not establish an ex-ante locked prediction. Independently created locked evidence is not modified by this app update.

## Validation and architecture

```sh
python -m pytest -q
python scripts/reproduce_library.py
```

`lab/proforma.py` uses the inherited Project 1 signed-FCFF DCF through `lab/valuation.py`. `lab/library_analysis.py` uses the Project 2 weight, turnover and stress arithmetic in `lab/portfolio.py`; changed valuations affect portfolio screening and scenarios. `lab/assistant.py` rejects AI output with unsupported figures, invalid references, stale input hashes or a contradictory screen signal. Human challenge remains required; a structure check does not prove the AI's reasoning.

The two pages are in `app_pages/`, their presentation in `lab/company_ui.py` and `lab/portfolio_ui.py`, shared state in `lab/workspace.py`, and the frozen library in `cases/universe/` with manifest `cases/sp500-universe.json`. Maintainer-only acquisition scripts are in `scripts/`; they are not an end-user import feature. They require Beautiful Soup, lxml and pypdf, included in the lock.

The previous interface is retained in `legacy/capstone_ui.py` for regression and traceability. Its synthetic reference cases and original evidence are **archived examples**, not the data shown by the new app. Current memo, validation, launch draft, recording guide and manifest now describe the ten-company interface. Personal adoption, AI challenge, the new locked experiment, videos and transcripts remain pending. The current example report is `outputs/library/report.md`; `python scripts/reproduce_library.py` regenerates its calculations.
