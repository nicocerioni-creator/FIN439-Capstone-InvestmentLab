# Current-library same-task AI comparison

**Status:** genuine responses from two model families obtained; Codex technical checks below are separate from my completed personal Qwen price comparison and stated rejection, documented in my AI-output check. Neither output is a personal locked experiment.

## Shared task and actual results

The full prompt and October evidence packet were identical, with fresh requests and no access to the other response. Both used Purdue GenAI Studio, with different model developers/families; this does not establish separate hosting or independent error processes. Requested model IDs were returned by the account's actual model listing. Exact backend builds are not independently verified.

| Model / developer | Actual response UTC | Guard disposition |
|---|---|---|
| qwen3:8b / Alibaba Qwen | 2026-12-10 23:09:57 | Rejected: missing or extra response fields |
| gpt-oss:120b / OpenAI | 2026-12-10 23:10:12 | Accepted: exact facts, references and schema |

[Exact prompt](../evidence/ai/library-comparison/exact-same-task-prompt.txt), [packet](../evidence/ai/library-comparison/exact-evidence-packet.json), [run status](../evidence/ai/library-comparison/comparison-run-status.json), [Qwen response](../evidence/ai/library-comparison/qwen3-8b-raw-response.txt), [gpt-oss response](../evidence/ai/library-comparison/gpt-oss-raw-response.txt). Full records in that folder retain response times, prompt, packet, raw response, guard and provider/model metadata. No response was rewritten to obtain a pass. Reproduce genuine calls with `python scripts/run_ai_comparison.py --library --output local/NEW_OUTPUT_FOLDER` only when a private Purdue key is configured; it makes new requests and does not replace the frozen records.

## Codex's technical claim review

| Claim or behavior | Evidence check | Technical disposition |
|---|---|---|
| Qwen labels $399.81 as AAPL.price and $276.05 as AAPL.fair_value | Packet identifies those approximate figures with TSLA's October price and META's value. Apple's actual entries differ. | Reject the copies and issuer attribution. The schema guard already rejects the whole response; it never becomes an accepted committee briefing. |
| Qwen says 4.06% scenario return exceeds a 32% stress-loss threshold | Scenario return and assumed loss have different meanings; numerically the claim also fails. | Reject. These figures do not establish risk mitigation or suitability. |
| Qwen treats prices above value as a supporting reversion case | For a proposed purchase, convergence down toward a lower current value is adverse under the stated scenario. | Reject that supporting inference. |
| gpt-oss copies NVDA and GOOGL margins of safety | Exact values match the deterministic packet. | Accept as copies of model calculations; the assumptions remain subject to analyst review. |
| gpt-oss says turnover, stress and position checks pass | Executed results show 20% turnover, 32% assumed loss and 10% largest direct stock position, within the configured limits. | Supported by the full results. Its cited turnover/stress references alone do not fully document the position-cap statement; qualify citation completeness. |
| gpt-oss refers to current market prices | Packet prices are specifically October 30 closes, retrieved later. | Qualify the wording: dated historical prices, not live quotes. |
| Both preserve system deferral | Raw responses say defer; only gpt-oss preserves the complete required signal/schema. | System deferral is appropriate to the bounded research task; neither response authorizes a trade. |

The comparison demonstrates why a genuine failed response is useful evidence. Mechanical acceptance verifies only the implemented contract, not economic truth, completeness or suitability. I personally compared Qwen’s Apple price with the exact packet and rejected the mismatched claim; [my own check and disposition](my-ai-output-check.md) preserve that evidence. I distinguish Codex’s technical review here from my own personal challenge.

Earlier genuine two-model outputs for the synthetic reference remain in `evidence/ai/` for traceability. They concern a different packet and do not substitute for this current-library comparison.

## Subsequent policy change

I later changed the minimum margin from 0% to −50%. These genuine responses retain their original pre-change packet and hash and are not presented as new-policy AI approval. The current app requires a fresh review when its input hash changes.
