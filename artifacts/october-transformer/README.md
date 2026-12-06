# Work Bundle: October Transformer Modeling

Accenture 1D Contract Review Challenge

## Outcome

Compare weighted and unweighted ModernBERT-base candidates using the frozen September data interface and document the selected transformer.

## Source and provenance

Primary source: [`notebooks/october_transformer_colab.ipynb`](https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge/blob/main/notebooks/october_transformer_colab.ipynb). This report describes the inspected main-branch notebook and its saved outputs. Proposed packaging revision: `799cf116cba44c6c87444d3b70f9191720d6fdc5`; confirm that the notebook and dependencies match that revision before finalizing.

## Work completed and methodology

Use ten independent outputs, mask-aware binary cross entropy, seed 42, three epochs per candidate, effective batch size 8 and maximum sequence length 4096. Derive positive class weights from training only. Select checkpoints by validation loss and category thresholds by validation F1.

## Recorded results

The notebook records a maximum observed token length of 3719 and no truncation under the 4096-token limit.

| Candidate | Best epoch | Macro F1 | Micro F1 |
|---|---:|---:|---:|
| A (unweighted) | 1 | 0.7638 | 0.8083 |
| B (weighted) | 3 | 0.7675 | 0.8056 |

Candidate A is selected in the notebook based on higher micro-F1 and precision, fewer false positives and lower validation loss, despite Candidate B's slightly higher macro-F1. The saved outputs record a successful frozen-package load and a label-free smoke test producing 20 finite scores for two chunks.

## Supporting files and evidence

Include the primary notebook and relevant environment specifications, together with the following dependencies and evidence:

Four frozen chunk/label CSVs, split manifest, `configs/Accenture_October_Transformer/` (confirm contents), frozen model weights, tokenizer, category order, thresholds, metadata and hash records. Confirm external Colab outputs and exact paths before packaging.

This inventory is provisional until the committed paths and data-sharing restrictions are checked. Preserve repository-relative paths in `files/`.

## Verification and reproduction

Verify model and tokenizer hashes, record the GPU and package versions, load the frozen package, reproduce label-free validation scoring and compare saved results. Full retraining requires a suitable compute environment.

Record actual commands, environment versions, exit status and results in `verification.json`. Record file sizes and SHA-256 hashes in `manifest.json`. Verify the Git source bundle and snapshot consistency against the declared revision.

## Limitations

The notebook uses Colab uploads and runtime-specific paths. Model weights may be external or too large for Git. The recorded smoke test does not establish full validation reproduction or completion of all October gates. Do not claim official-test authorization.

## Handoff status

- [x] Report drafted from inspected notebook evidence.
- [ ] Source revision and complete dependency inventory confirmed.
- [ ] Source snapshots and Git bundle generated and verified.
- [ ] Independent execution and verification recorded.
- [ ] Manifest generated and integrity checked.

Status: draft; artifact completion and milestone acceptance are not asserted.
