# My Video 2 script — technical walkthrough

**Target: about 7–8 minutes; maximum: 10 minutes.** This is AI-assisted preparation, not my actual transcript or timestamp index. I will keep my face visible. I will speak the quoted text and use the bold lines as screen directions.

## Five tabs in order

1. **App** — Portfolio and Company research.
2. **README and repository** — setup, dependencies, and links to source files.
3. **Forecast and DCF code** — `lab/proforma.py`; use its visible import/call to explain the DCF wrapper and Project 1 engine.
4. **Portfolio and AI code** — `lab/library_analysis.py`; show `analyze` and `packet`, and explain that `lab/assistant.py` supplies the prompt, Purdue call and guard.
5. **My validation evidence** — `docs/validation-and-ai-use.md`; find the shared-input failure, locked experiment, and clean-clone result on this one page.

I will keep this script in a separate window and share Safari. I will keep my face visible and keys and unrelated tabs off-screen. Suggested times are rehearsal targets, not actual timestamps.

## 0:00–0:35 — Opening

**Open tab #1: App.** Show Portfolio.

**Say:**

> I used OpenAI Codex to help implement, test and document my Investment Lab. I used Purdue-hosted GPT-OSS and Qwen for research-review and comparison records. This script was prepared with AI assistance.
>
> The analysis and decisions are mine. This is education, not investment advice.
>
> In this video, I will show how my app connects company financials, valuation, portfolio checks and an AI review, and how I tested those connections.

## 0:35–1:20 — How to run it

**Open tab #2: README and setup.** Point to “Start the app” and the installation commands.

**Say:**

> My README explains how someone can create a Python environment, install the dependencies and start the Streamlit app. The project also includes a dependency lock file so the tested package versions are identifiable.
>
> The app has two pages and ten preloaded operating companies. Their annual financial data and dated price observations are bundled, so the financial models do not need an active SEC connection or an API key. Purdue AI is a separate connection for research review.

## 1:20–2:15 — Historical data and forecasts

**Open tab #1: App.** Click Company research, select NVIDIA, then select Historical financials and Sources & methodology. Point to an SEC filing link and the source table.

**Say:**

> Each company has three annual financial periods and links to eligible SEC filings. The source table identifies reported values and the mappings or calculations used to build the model.
>
> The historical cutoff is the October thirtieth close. December first prices are displayed later for comparison, and do not enter the historical valuation or AI evidence packet. The data was assembled retrospectively, so I do not present the results as an October forecast made before December.
>
> I can change revenue growth, operating margin, the discount rate and other assumptions. Those forecast assumptions are modeling choices, not reported SEC facts.

## 2:15–3:15 — Forecast and DCF code

**Open tab #3: Forecast and DCF code.** Find `def project` using Command+F. Point to the forecast function and its call to `dcf`; the code imports that wrapper from `lab/valuation.py`.

**Say:**

> The project function takes the historical financials and editable assumptions and builds forecast income, balance-sheet and cash-flow figures. It calculates free cash flow to the firm and checks whether projected balance sheets reconcile and whether cash stays nonnegative.
>
> The DCF function passes those cash flows to the signed cash-flow engine I retained from Project One. Signed means a negative cash flow stays negative; the model does not silently replace it with zero.
>
> The model discounts free cash flow using WACC, the weighted average cost of capital. It adds a terminal value and then adjusts enterprise value for modeled debt, cash and other claims before dividing by common shares. That gives the calculated value per share.
>
> Terminal growth must be below WACC. The model also relies on a sustainable positive terminal cash flow, so those assumptions require judgment.

## 3:15–4:10 — Connection to the portfolio

**Open tab #4: Portfolio and AI code.** Find `def analyze`. Point to company results, the margin check, and the calls for weights, turnover and stress.

**Say:**

> This analyze function is where the corporate and investment components connect. It receives each company’s calculated value and whether the forecast passes its financial checks. Those results affect whether an added stock passes the portfolio’s margin-of-safety rule.
>
> It also uses the portfolio arithmetic adapted from Project Two: weights must add to one hundred percent, turnover measures how much changes, and an assumed shock estimates a scenario loss.
>
> My current minimum margin rule is negative fifty percent. That allows a price up to fifty percent above the calculated DCF value, so a pass does not mean the stock is selling below modeled value. ETF holdings can also create indirect exposure to the same stocks; my app does not calculate that overlap.

## 4:10–4:50 — Show a real failure

**Open tab #5: My validation evidence.** Find “Shared-input failure” with Command+F. Point to the NVDA terminal-growth-equals-WACC test and the blocked result.

**Say:**

> This is a saved engineering test of the connection. The trigger sets NVIDIA’s terminal growth equal to WACC. That makes the perpetuity invalid.
>
> The result is blocked: the NVIDIA valuation becomes unavailable and the portfolio cannot treat the proposed addition as a valid calculation. The scenario value also becomes unavailable.
>
> This is a software failure test. It is separate from my personal locked experiment.

## 4:50–5:50 — Purdue AI and its guard

**Open tab #4: Portfolio and AI code.** Find `def packet` using Command+F. Point to the evidence packet; explain that `lab/assistant.py` contains `build_prompt`, `call_purdue` and `validate_output`.

**Say:**

> The app sends a bounded evidence packet to Purdue and asks for a supporting case, a countercase and questions for research. The AI works with evidence from the model; it does not change the deterministic portfolio calculation.
>
> The output guard checks the response structure, evidence references, exact numerical values and units, the current input hash and whether the AI preserved the portfolio signal. It rejects the whole response if those checks fail.
>
> The guard has an important limitation: it cannot establish that an interpretation is financially correct. I still have to challenge material claims. In my personal check, I rejected Qwen’s Apple price claim because it did not match the evidence packet.

## 5:50–6:50 — My locked experiment

**Open tab #5: My validation evidence.** Find “My completed locked run” with Command+F. Point to the DCF values and the unchanged portfolio-screen result.

**Say:**

> I published my own prediction before running this experiment. With AI off, I then ran the comparison and wrote my initial reconciliation.
>
> I changed two assumptions together: NVIDIA revenue growth from twenty to thirty percent and operating margin from about fifty-nine to fifty-five percent. The combined scenario raised calculated DCF value from about one hundred eighteen dollars to one hundred fifty-four dollars per share.
>
> NVIDIA passed my valuation rule after the change, but the overall portfolio remained in review because Alphabet still failed its separate check. Changing two inputs together shows their combined effect; it does not isolate each one.
>
> I made mistakes estimating some figures in my original explanation. I preserved that record and kept later AI-assisted arithmetic corrections in a separate addendum.

## 6:50–7:35 — Reproducibility and limitations

**Stay on tab #5: My validation evidence.** Find “Current-version clean-clone result” with Command+F. Point to the tested commit, passing tests, exact replay and HTTP statuses.

**Say:**

> This clean-clone record shows an anonymous GitHub clone, a new virtual environment, dependency installation, passing tests, an exact replay of the saved results and successful app health checks. It used the same Mac and download caches; it was not a new operating system or a Windows test.
>
> The financial model also has limits. It uses annual accounts without an interim-quarter bridge, holds several financing balances fixed and depends on assumptions about growth, reinvestment and terminal value. December observations are later comparisons, not proof of a prediction made in October.
>
> I use this system for research and learning. My recommendation is to revise it before live decision use, with better-supported assumptions and further validation.

## After recording

I will keep the real recording under 10 minutes, upload it as Unlisted or Public with captions, record its actual title and duration, and correct the transcript against my audio. These planned times and this script are not my finished transcript or actual timestamp index.
