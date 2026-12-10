I used OpenAI Codex for implementation, source mapping, tests and this draft, and Purdue-hosted gpt-oss:120b for guarded research review. Same-task model comparison evidence is identified in the validation record.

The analysis and decisions are mine. This is education, not investment advice. **Draft for Nicolas Cerioni's review; financial and system-use recommendations below are proposed, not yet adopted.**

# Committee decision memo

**Analyst:** Nicolas Cerioni. **Historical analysis date:** October 30, 2026 close. **Prepared:** December 10, 2026. **Later comparison:** December 1 close. This is retrospective annual-only research, not an ex-ante price prediction.

## Decision and evidence

The decision is whether to sell 20 percentage points of VOO to fund 10% direct positions in NVIDIA and Alphabet. Starting holdings are VOO 50%, QQQ 30%, SCHD 20%; the proposed allocation is VOO 30%, QQQ 30%, SCHD 20%, NVDA 10%, GOOGL 10%. At the illustrative $5,000 portfolio value, this means selling $1,000 of VOO and allocating $500 to each stock. This is the allocation discussed in chat, not a broker-confirmed trade or an adopted recommendation. [Executed report](../outputs/library/report.md); [replay configuration](../cases/library-review.json).

**Proposed financial recommendation: defer these two stock additions under the current assumptions.** The weights are valid, but both additions fail the valuation rule:

| Stock | October 30 close | Calculated DCF value | Maximum price under −50% minimum margin |
|---|---:|---:|---:|
| NVDA | $204.64 | $117.70 | $176.55 |
| GOOGL | $279.84 | $114.40 | $171.60 |

The October prices exceed calculated values by $86.94 and $165.44 per share respectively. The app now shows these comparisons and the reason for review beside the allocation. Margin of safety is `1 − price / DCF value`; maximum buy price is `DCF value × (1 − required margin)`. The user selected a −50% requirement, which permits a price up to 150% of DCF value. Both prices still exceed their permitted ceilings. This rule tolerates a premium and provides no discount cushion. Passing that threshold would still require broader financial judgment.

The rule is conditional on a simplified DCF. NVIDIA's seeded revenue growth is capped at 20% annually. Operating-margin, D&A and capex ratios start from averages of three annual observations; WACC starts at 10% and terminal growth at 2.5%. These are editable teaching assumptions, not SEC forecasts or consensus estimates. A low value under them does not independently prove a security is overpriced. Assumptions must be defended before changing them to obtain a desired result.

The proposal has 20% one-way turnover and a 32% loss under the chosen simultaneous shocks. The maximum direct stock weight is 10%, below the 30% preset. These passing checks do not override the valuation failures. ETFs also own these issuers indirectly; combined issuer exposure is unknown. The five-year illustration of approximately $6,102 and 4.06% annualized return assumes stocks reach today's modeled value and ETFs earn the selected 7% annual rate. It excludes stock dividends, taxes and fees and is not an expected-return estimate.

## System-use judgment and reversal conditions

**Proposed system recommendation: REVISE before relying on it for live investments; use for bounded research meanwhile.** The system joins inherited corporate DCF and portfolio arithmetic, provides inspectable sources and distinguishes failed valuation rules from invalid inputs. Its Purdue component supplies evidence-linked supporting and opposing arguments. A guard and actual analyst challenge control research-packet readiness; neither certifies financial truth.

The ten-company library contains three eligible annual filings per company, sourced historical facts and dated Yahoo closes. Projection years are rolling twelve-month scenarios from the cutoff, carrying forward annual balances without an interim quarterly bridge. Debt and several other balances remain fixed. Company-specific normalization of noncash charges, noncontrolling interests, share counts and debt classifications is disclosed. Restricted/operating cash, financing leases, dilution and sustainable reinvestment merit deeper review. Banks, insurers, REITs and financial businesses are outside scope.

Reconsider the stock additions only after source/mapping review and economically defensible assumptions support the required margin, with feasible forecast funding and acceptable exposure and portfolio limits. Reconsider the system-use restriction after personal AI challenge, the AI-off locked experiment, current-version clean-install evidence and the final signed-off judgment are documented. New contradictory financial facts, invalid WACC/terminal-growth pairing, financing shortfalls or failed portfolio limits trigger renewed review.

**Committee ask:** review the proposed deferral of the two additions and the conditions for improving the research system. Nicolas's final disposition remains to be supplied. December prices are later observations only; agreement with a later price would not validate a retrospectively assembled forecast.
