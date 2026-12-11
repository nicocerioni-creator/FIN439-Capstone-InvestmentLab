#!/bin/zsh
# Mechanical launcher. Run personally with AI assistance off.
cd -- "${0:A:h}" || exit 1
if [[ ! -x .venv/bin/python ]]; then
  print 'The project Python environment is missing. Follow README setup first.'
  read '?Press Return to close.'
  exit 1
fi
snapshot=$(git log -1 --format=%H -- scripts/run_locked_experiment.py)
.venv/bin/python scripts/run_locked_experiment.py \
  --library \
  --expected-input-count 2 \
  --first-prediction-commit feb74f413d227f38b51e0dffcd7bc9667c96470b \
  --prediction-commit "$snapshot" \
  --prediction-file evidence/locked/nvda-user-prediction-20261211T004646Z.txt \
  --before cases/library-locked-baseline.json \
  --after evidence/locked/nvda-prepared-after-case.json \
  --output evidence/locked/nvda-combined-actual-run
status_code=$?
if [[ $status_code -eq 0 ]]; then
  print 'Finished. Read comparison.md first, then before-result.json, after-result.json and audit.json in evidence/locked/nvda-combined-actual-run.'
  print 'Write your own explanation with AI still off. Preserve the original prediction.'
else
  print 'The runner stopped. Read the error above; do not change your original prediction.'
fi
read '?Press Return to close.'
exit "$status_code"
