# Personal locked experiment — current app instructions

**Status: original user NVDA prediction published before execution; AI-off authorship confirmation and two-input scope clarification pending. No designated run completed.** This protocol and baseline were prepared with AI; the prediction and chosen changed input must be Nicolas's own work with AI disabled. Existing locked files are untouched. Use a new filename/folder for this record rather than overwriting earlier material.

## What the baseline is

`cases/library-locked-baseline.json` is the starting set of inputs, prepared from the sourced ten-company library. It includes annual financials, October prices, forecast assumptions and the discussed portfolio configuration. The baseline includes the user-selected −50% minimum margin of safety. It contains no prediction or selected changed input. It is not a real-account verification or an adopted recommendation. `cases/library-review.json` and `outputs/library/` are a separate reproducible engineering example.

The comparison runner below uses `lab/library_analysis.py:analyze`, the current app's finance logic. The older runner mode without `--library` uses the archived reference; do not use that mode for this new record.

## Before starting

Confirm the current app/source changes have been pushed to GitHub. Open a terminal in the project folder and activate the environment:

```sh
source .venv/bin/activate
```

Stop this conversation and disable AI/editor suggestions before selecting the material input. Keep AI off through the prediction, changed-input run and your initial reconciliation. Do not ask AI which input to choose, what its value should be, or what outcome to predict.

## Your prediction, before execution

Independently choose one material numeric input from the baseline and its new value. Write a new plain-text prediction in your own words. Include the exact input path/name and units, old and new values, expected numerical direction, financial reasoning and expected portfolio-decision effect. If you expect the decision to stay unchanged, explain why. Include a real timestamp and an accurate AI-off authorship statement. Do not execute the changed case first.

Save your prediction under a NEW path, for example `evidence/locked/current-app-prediction.txt`. The filename is only a suggested location, not prediction content. Then publish the original prediction:

```sh
git add evidence/locked/current-app-prediction.txt
git commit -m "Record my AI-off prediction before the experiment"
git push origin main
git rev-parse HEAD
```

Copy the full forty-character hash printed by the last command. Confirm the file is visible on GitHub at that commit before proceeding. Never rewrite the published prediction after seeing results. The runner verifies published bytes; this cannot establish unaided authorship by itself.

## Execute with AI still off

Copy the baseline to a separate local file:

```sh
cp cases/library-locked-baseline.json local/current-app-after.json
```

Open that copy in a normal text editor. Change ONLY the one numeric input you independently selected to the value in your published prediction. Keep all other fields, including timestamps and labels, unchanged. Save the copy. This editing instruction deliberately supplies no selected input, value or prediction.

Run the following command, replacing `YOUR_FULL_PREDICTION_COMMIT_HASH` with your actual hash:

```sh
python scripts/run_locked_experiment.py --library --before cases/library-locked-baseline.json --prediction-commit YOUR_FULL_PREDICTION_COMMIT_HASH --prediction-file evidence/locked/current-app-prediction.txt --after local/current-app-after.json --output evidence/locked/current-app-run
```

The runner checks publication and baseline/engine consistency, requires exactly one numeric change, then writes original inputs, changed inputs, both actual results and an audit record. It refuses to overwrite an existing result folder. It does not write or assess your prediction. If an input makes a valuation invalid, that actual failure is evidence to explain, not a reason to retroactively change the prediction.

## Your reconciliation

With AI still off, inspect `before-result.json`, `after-result.json` and `audit.json`. Record actual numerical direction, the screen/constraint changes and the portfolio-decision effect. Explain any difference from your prediction and any unchanged decision. Put your real explanation in a separate new text file. Commit and push the results and reconciliation while preserving the original prediction.

After this is complete, return for help organizing the evidence into the validation record. Later AI assistance must be dated and distinguished from the unchanged AI-off work. A demonstration, automated test or retrospective October/December comparison cannot substitute for this personal experiment.
