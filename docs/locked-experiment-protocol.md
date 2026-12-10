# Personal Locked Changed-Input Record — neutral protocol

**Status: not completed. No prediction or selected scenario has been authored by Codex.** Automated sensitivity/failure fixtures elsewhere are separate and cannot substitute for this record.

1. Stop AI assistance, including this conversation and integrated editor suggestions. Independently choose one material input and its old/new values. Do not ask AI to choose it or develop the prediction. Do not execute the selected changed scenario in advance.
2. With AI off, write your own file, for example `evidence/locked/prediction.txt`. Include the exact input and units; old/new values; expected numerical direction; finance reasoning; expected investment-decision/allocation effect; and why if you expect no decision change. Include your timestamp and an accurate AI-off authorship statement.
3. Save, commit **and push** that original file before the comparison. Preserve the app/reference baseline used. Record the full commit hash and timestamp. Confirm the file is visible at that commit on GitHub. Never overwrite the prediction after execution; corrections belong in a separate dated reconciliation.
4. Keep AI off. Prepare a changed-case JSON with exactly your chosen input changed from `cases/reference.json`. Do not use a computed result as an independent input. Use either the app carefully after publication or the guarded command below. Keep both before and after outputs.
5. The optional runner verifies the prediction's published bytes and baseline snapshot before calculations. It does not certify authorship or judge the prediction's quality. Replace argument descriptions with your own real paths/hash:

```sh
python scripts/run_locked_experiment.py --prediction-commit YOUR_FULL_COMMIT_HASH --prediction-file evidence/locked/prediction.txt --after local/your-changed-case.json
```

6. Inspect actual before/after values, screen/constraint results and allocation effect with AI still off. Record what changed, what did not, and the financial reason. If the action stays the same, support that explanation with the relevant evidence; numerical direction alone is insufficient.
7. After completing the AI-off run, return with the original prediction, published hash, timestamps and actual outputs. AI may then help organize the evidence and compare the actual result with your unchanged prediction. Clearly date this later assistance.

The runner was implemented as a generic tool. No designated personal changed-input run has been executed. A missing record remains missing evidence, not a fabricated retrospective prediction.
