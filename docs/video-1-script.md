# My Video 1 script — build process and AI-output check

**Preparation script assisted by Codex; not a transcript or actual timestamp index.** My target is 4½–5 minutes. The times below are rehearsal targets. I will speak the quoted text, not the screen directions, and adjust wording I cannot personally defend. My face should remain visible.

## Before I record

I will open these items in advance:

1. My running app at `http://localhost:8501`, showing Portfolio.
2. `docs/reuse-map.md` in my editor, at the table and Active ten-company interface section.
3. Safari tab 1 of the three new tabs: **Qwen response**, with `AAPL.price` and `399.81` near the top.
4. Safari tab 2: **evidence packet**, with `AAPL.price` and `344.6300048828125` near the top.
5. Safari tab 3: **two-model comparison**, at the table showing Qwen rejected and GPT-OSS accepted.

These are the three adjacent Safari tabs I opened, in that left-to-right order. My app tab is separate.
6. `evidence/locked/nvda-combined-actual-run/comparison.md`, at the NVDA valuation and portfolio-screen tables.

I will keep keys, `.env` and unrelated personal tabs off-screen. I will not rerun the locked experiment or edit my original prediction/reconciliation for this recording.

## 0:00–0:30 — My opening

**Show:** My app’s Portfolio page, with my face visible.

**Say:**

> I used OpenAI Codex to help build, revise, test and document my Investment Lab. I also used Purdue-hosted GPT-OSS and Qwen for research-review and comparison records. This recording script was prepared with AI assistance.
>
> The analysis and decisions are mine. This is education, not investment advice.
>
> My goal was to connect company valuation with an actual portfolio decision, so changing assumptions would affect the investment screen.

## 0:30–1:10 — My design choices

**Show:** Portfolio allocations. Click Company research and briefly open the company dropdown; leave NVDA selected.

**Say:**

> I wanted to research businesses and see whether adding them made sense for my portfolio. I simplified the app to two pages: Portfolio and Company research.
>
> I chose ten preloaded companies and removed the optional upload feature. Each company has three annual financial periods supported by eligible SEC filings. I can inspect sources and change forecast assumptions.
>
> October thirtieth is the historical analysis cutoff. December first prices are later comparisons. The data was assembled retrospectively, so I do not present this as a stock-price forecast made before December.

## 1:10–1:45 — My project reuse

**Show:** `docs/reuse-map.md`. Point briefly to the Project 1 DCF row and Project 2 portfolio row; avoid a detailed code walkthrough.

**Say:**

> I reused substantive work from both earlier projects. Project One supplied the signed free-cash-flow valuation engine. Project Two supplied portfolio-weight checks, turnover arithmetic and scenario-risk calculations.
>
> Codex helped adapt that work into one application. The important connection is that calculated company value and model validity enter the portfolio screen. Valid percentages alone cannot clear an investment whose valuation fails the chosen rule.
>
> I preserved the original source and documented the adaptations rather than treating this as an unrelated third project.

## 1:45–2:50 — My actual AI-output check

**Show:** Click the **first of the three new Safari tabs** (Qwen response). Point to `AAPL.price` and `399.81` near the top. Then click the **second tab** (evidence packet) and point to `AAPL.price` and `344.6300048828125` near the top.

**Say:**

> My most concrete AI check involved Apple. In the actual Qwen response, Apple’s stock price was listed as three hundred ninety-nine dollars and eighty-one cents. I compared that claim with the exact evidence packet supplied to the model. The packet listed approximately three hundred forty-four dollars and sixty-three cents.
>
> I identified that discrepancy myself and rejected the mismatched price claim. The later arithmetic check refined the difference to fifty-five dollars and eighteen cents.
>
> I also believe the app’s Apple DCF estimate is conservative, but that is a separate judgment about assumptions. It does not make an incorrect historical quote valid.
>
> Qwen’s response was rejected by the app’s output guard for failing the required response structure. My check shows why I also need to examine the actual financial claims.

## 2:50–3:25 — My two-system comparison

**Show:** Click the **third new Safari tab** (two-model comparison). Point to the table: `qwen3:8b` — **Rejected**, then `gpt-oss:120b` — **Accepted**.

**Say:**

> The saved comparison used the same prompt and evidence with two different model families: OpenAI GPT-OSS and Alibaba Qwen. Both were hosted through Purdue.
>
> GPT-OSS passed the mechanical output checks; Qwen did not. Passing means the response satisfied the guard, not that every interpretation was financially correct.
>
> I preserved both responses, including the failure. They used an earlier policy snapshot, so I do not treat them as fresh approval of every later app change.

## 3:25–4:15 — My locked experiment

**Show:** `evidence/locked/nvda-combined-actual-run/comparison.md`. Point to fair value, then the unchanged portfolio screen.

**Say:**

> I independently wrote and published my NVDA prediction before the run. I increased annual revenue growth from twenty to thirty percent and reduced operating margin from approximately fifty-nine to fifty-five percent. I then ran and wrote my initial reconciliation with AI off.
>
> Calculated DCF value increased from about one hundred eighteen dollars to one hundred fifty-four dollars per share. NVDA passed my minus-fifty-percent margin rule, but the overall portfolio still needed review because Alphabet failed its unchanged check.
>
> I made mistakes in some estimated figures in my explanation. I preserved my original record and kept later AI-assisted arithmetic corrections in a separate addendum.

## 4:15–4:50 — My judgment and limitation

**Show:** `docs/decision-memo.md`, at “My system-use recommendation: revise before live use.” My saved experiment results are separate from the live app’s currently selected assumptions, so I will not imply that the live app automatically loaded the changed case.

**Say:**

> My conditional NVDA buy view is my judgment, not proof of a bargain: its changed DCF value remains below the October market price. My minus-fifty-percent rule permits a premium to modeled value.
>
> My separate system recommendation is to revise before live use. I find the app useful for research and learning finance, but it is not ready for investment decisions. Stronger assumptions need supporting evidence.
>
> AI helped build the tool and organize the evidence. I remain responsible for checking its claims and defending the conclusions.

## My rehearsal and upload

I will rehearse once with a timer. At roughly 130–140 spoken words per minute, plus short screen switches, this should fit about 4½–5 minutes. I will keep it below the actual six-minute limit. These planned markers are not the timestamps of my finished recording.

After recording I will preserve the actual duration, upload an Unlisted or Public YouTube link with captions, and correct the real transcript. I will not submit this preparation script as `transcript-video-1.txt`.
