# Work Bundle: Keyword Baseline (Issue #8)

Accenture 1D Contract Review Challenge

## Outcome

Establish a frozen rule-based detector for the ten Core Categories.

## Source and provenance

Primary source: [`notebooks/keyword_baseline.ipynb`](https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge/blob/main/notebooks/keyword_baseline.ipynb). This report describes the inspected main-branch notebook and its saved outputs. Proposed packaging revision: `799cf116cba44c6c87444d3b70f9191720d6fdc5`; confirm that the notebook and dependencies match that revision before finalizing.

## Work completed and methodology

Score evidence groups using anchor +2, support +1 and counterevidence -1, group maximum and a zero floor. Select integer category thresholds by highest validation F1, then recall, then lower threshold. Score text before joining labels; exclude masked pairs during evaluation.

## Recorded results

The notebook records 184 rule IDs and successful checks of the rules and prediction hashes against freeze records. Recorded validation macro-F1 is 0.673 and micro-F1 is 0.690. Non-Transferable License has F1 0.911 and Anti-Assignment 0.786. Overlapping categories, particularly assignment/control and liability categories, are identified as sources of errors.

## Supporting files and evidence

Include the primary notebook and relevant environment specifications, together with the following dependencies and evidence:

`configs/keyword_rules_v1.json`, `configs/keyword_freeze_v1.md`, `configs/keyword_thresholds_v1.json`, `src/keyword_baseline/`, `notebooks/text_normalization.py`, validation chunks and labels, `reports/keyword_baseline/` (including metrics, predictions, threshold search, decision tables and weak-behavior report).

This inventory is provisional until the committed paths and data-sharing restrictions are checked. Preserve repository-relative paths in `files/`.

## Verification and reproduction

Check recorded hashes, rerun the scoring and evaluation modules in the project environment, and compare predictions and metrics. The optional notebook rerun uses a Unix-style virtual environment path; adapt it to the Windows interpreter before execution.

Record actual commands, environment versions, exit status and results in `verification.json`. Record file sizes and SHA-256 hashes in `manifest.json`. Verify the Git source bundle and snapshot consistency against the declared revision.

## Limitations

Validation thresholds are selected on validation data; results are not official-test estimates. Freeze checks are recorded notebook outputs, not newly executed checks.

## Handoff status

- [x] Report drafted from inspected notebook evidence.
- [ ] Source revision and complete dependency inventory confirmed.
- [ ] Source snapshots and Git bundle generated and verified.
- [ ] Independent execution and verification recorded.
- [ ] Manifest generated and integrity checked.

Status: draft; artifact completion and milestone acceptance are not asserted.
