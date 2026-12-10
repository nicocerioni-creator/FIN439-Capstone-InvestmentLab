I used OpenAI Codex to assist development, source mapping, tests and this draft, and Purdue-hosted gpt-oss:120b for guarded research review. Genuine same-task model-comparison evidence is documented separately.

The analysis and decisions are mine. This is education, not investment advice. This draft awaits my review; personal verification and final investment judgments are not inferred from generated code or writing.

# Making the price of a stock part of the conversation

A company can interest me without being an attractive purchase at every price. That distinction is the central problem my Investment Lab addresses. I wanted to connect company financials, valuation assumptions and portfolio percentages so that an allocation could be questioned with specific evidence. A tidy set of weights should not hide a weak investment case.

The app is my FIN 43900 capstone. It combines corporate analysis and investment analysis from my earlier projects. Project 1 supplied the signed free-cash-flow-to-the-firm valuation engine and accounting logic. Project 2 supplied custom-allocation checks, turnover arithmetic and scenario-risk calculations. The capstone connects those components: a company's calculated value and whether its forecast is usable directly affect the portfolio screen.

The interface now has two pages. Portfolio shows starting holdings, target weights, simulated purchases and sales, scenario results and research checks. Company research provides a dropdown for ten selected large operating companies, their historical financials, editable forecasts, DCF and reverse DCF. Source records are available alongside the calculations. Keeping a fixed library makes the intended workflow easier to operate and verify.

The companies are Apple, NVIDIA, Microsoft, Alphabet, Amazon, Broadcom, Meta, Eli Lilly, Tesla and Micron. Each has three annual financial periods supported by eligible SEC filings. Issuer-hosted copies are distinguished from SEC links. Reported facts and derived mappings are labeled separately. Banks, insurers, REITs and other financial businesses are excluded because applying the same corporate cash-flow model to them would need different financial reasoning.

The historical boundary is October 30, 2026. December 1 closing prices appear as later comparisons, with source and retrieval information. They do not feed the historical valuation or its AI packet. The data was gathered retrospectively, so this exercise cannot establish that an October prediction was actually locked before December. That timing distinction needs to stay visible even if a calculated number appears persuasive afterward.

A portfolio example makes the connection concrete. Starting weights are 50% VOO, 30% QQQ and 20% SCHD. The discussed alternative reduces VOO to 30% and allocates 10% each to NVIDIA and Alphabet. The target totals 100%, and sales fund the purchases. Those arithmetic checks pass, but the valuation checks require additional review.

Under the starting assumptions, NVIDIA's DCF value is approximately $117.70 against an October close of $204.64. Alphabet's value is approximately $114.40 against $279.84. The interface displays those prices together and explains the maximum price permitted by the chosen safety margin. The rule is now visible as a financial comparison instead of an unexplained warning beside a ticker.

Those results are conditional model judgments. Revenue growth, operating margins, capital spending, discount rates and terminal growth need defensible assumptions. NVIDIA's initial growth input is capped at 20% annually. The model uses annual accounts without an interim quarterly bridge and holds several financing balances fixed. Editing assumptions is useful for understanding dependence; obtaining a passing label does not establish that an optimistic assumption is justified.

The portfolio scenario also needs careful interpretation. It assumes that stocks reach their current modeled intrinsic values over the selected horizon and that ETFs earn explicitly entered annual rates. It excludes stock dividends, taxes, fees and new contributions. Historical return statistics are displayed separately. Neither historical performance nor DCF upside automatically becomes an expected portfolio return, and ETF ownership can create indirect issuer exposure that this model does not calculate.

Purdue AI supplies a supporting case, countercase and questions from a bounded packet of historical evidence. It must copy numerical facts exactly, cite valid references and preserve the deterministic screen. The entire response is rejected when those checks fail. An accepted response still needs my substantive challenge: mechanically correct citations can support an incomplete or misleading interpretation. Model agreement is not independent financial evidence.

The technical work includes automated tests, a reproducible current-library report and a shared-input failure that propagates from invalid valuation assumptions to a blocked addition. These checks support the implementation, while my separate AI-off locked experiment must document my own prediction before execution and my reconciliation afterward. My final committee judgment must state both the proposed financial action and whether the system is ready for decision use. Showing those limits is part of making the tool useful.
