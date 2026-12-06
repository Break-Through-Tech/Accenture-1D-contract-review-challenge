# Gate 3 Work Bundle: Validation Evaluation and Reproducibility Evidence

**Project:** Break Through Tech AI Studio — Accenture 1D Contract Review Challenge  
**Source notebook:** [`notebooks/gate3_evaluation.ipynb`](https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge/blob/main/notebooks/gate3_evaluation.ipynb)  
**Source notebook blob SHA:** `caf5f235b1fed1dde95ae79fc9390c693df05e3d` (GitHub `main` at review time)  
**Evaluation set:** `validation__gate3_chunking_v1`  
**Status:** Recorded validation evaluation and authorization **draft**; not an approved official-test evaluation.

> **Evidence boundary:** This report describes the code and saved outputs present in the linked notebook. The notebook was inspected, not executed as part of preparing this README. Numbers below are recorded notebook results; filesystem contents, produced files, the run receipt, and authorization signatures have not been independently inspected or verified here.

## Outcome

The notebook reproduces and cross-checks two frozen baselines—**keyword** and **TF-IDF**—on the saved Gate 3 **validation** chunk set. It validates input hashes, chunking configuration and contract membership; recomputes scores, decisions, thresholds and classification metrics; exercises the shared uncertainty and error-selection rules; and writes validation evidence plus a run receipt, artifact manifest and **unsigned authorization drafts**.

The recorded run evaluates **2,481 validation chunks** drawn from **82 contracts and 82 context groups**, with **10 Core Categories**, or **24,810 chunk–category predictions per baseline**. After excluding 164 masked pairs per baseline, each baseline contributes **24,646 evaluated rows**.

The notebook explicitly does **not** parse or score official-test records. It reads the official-test file's bytes only to compute a SHA-256 hash for a future authorization draft.

## Work completed

1. **Established the validation evidence contract.** Loaded the `768/512` validation chunks and labels, checked each chunk's SHA-256 text hash, enforced `gate3_chunking_v1` (`chunk_size=768`, `overlap=512`, `step_size=256`), asserted unique chunk IDs, confirmed membership against the frozen split manifest, and mapped contracts to context groups.
2. **Reproduced keyword predictions.** Loaded versioned rules and thresholds, checked alignment between category rules and shared text normalization, and recalculated all 24,810 scores. The saved notebook output reports **exact equality** with the committed keyword validation scores.
3. **Reproduced TF-IDF predictions.** Rebuilt the vectorizer and linear scoring from `selected_model.npz` and `selected_model.json`, verified array hashes, and compared the **24,646 unmasked** validation margins against committed values at `rtol=1e-8`, `atol=1e-10`. Recorded detections were identical.
4. **Enforced prediction and label contracts.** Verified unique `(chunk_id, category)` keys, ten predictions for every chunk, finite scores, consistent category thresholds, identical record keys for the two baselines, one-to-one label joins, and binary targets/masks. The notebook stores masked and unmasked rows in its row-level export but excludes masked rows from metrics and error populations.
5. **Reproduced selection thresholds.** Checked the specified tie-breaking order: maximize F1, then recall, then prefer the lower threshold. The recorded assertions passed for all ten categories in both baselines.
6. **Recomputed validation metrics.** Generated per-category confusion counts, precision, recall and F1; macro-F1 and pooled micro metrics; positive support by chunks, contracts and context groups; and low-support indicators. Confusion counts matched the committed baseline reports, allowing for documented rounding differences in a macro-F1 comparison.
7. **Exercised shared evaluation rules.** Produced paired context-group bootstrap intervals, full false-positive/false-negative populations, deterministic review-case sampling, and a two-reviewer practice sheet using shared logic in `evaluation.py`.
8. **Prepared reproducibility and authorization evidence.** Wrote seven validation CSV outputs, a content-addressed artifact manifest, a detailed run receipt, and official-test authorization **drafts**, but did not complete the human authorization.

## Inputs and provenance

| Input / dependency | Purpose |
| --- | --- |
| `data/gate3/validation_chunks_768_512.csv` | Validation chunk text, identifiers, configuration and text hashes |
| `data/gate3/validation_chunk_labels_768_512.csv` | Gold chunk–category targets and masks |
| `data/splits/split_manifest.csv` | Frozen split assignment and `context_group_id` mapping |
| `configs/keyword_rules_v1.json` | Frozen keyword rules |
| `configs/keyword_thresholds_v1.json` | Frozen keyword decision thresholds |
| `reports/keyword_baseline/validation_predictions.csv` | Committed keyword validation scores for exact comparison |
| `reports/keyword_baseline/validation_metrics.csv` | Committed keyword confusion counts |
| `reports/tf_idf_baseline/selected_model.npz` | Serialized TF-IDF model arrays |
| `reports/tf_idf_baseline/selected_model.json` | TF-IDF model metadata and per-array hashes |
| `reports/tf_idf_baseline/validation_margins.csv` | Committed TF-IDF scores for tolerance comparison |
| `reports/tf_idf_baseline/category_results.csv` and `config_summary.csv` | Committed TF-IDF metric references |
| `evaluation.py`, `text_normalization.py`, `src/keyword_baseline/` | Shared evaluation, normalization and keyword scoring logic |
| `requirements.txt` | Dependency record whose SHA-256 is included in the run receipt |
| `data/cuad/test.json` | **Read as raw bytes for its SHA-256 only; not parsed or used for evaluation** |

The notebook uses `PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()` and expects the repository structure shown above. The recorded Jupyter kernel metadata reports Python **3.12.1**; the actual run receipt is designed to record the execution environment and installed package versions.

### Recorded source-bundle identifiers

The saved notebook output reports the following **content-addressed bundle IDs**. They are identifiers printed by the code, **not independent proof that the underlying files are complete or unchanged today**:

| Bundle | Recorded ID |
| --- | --- |
| Gate 3 chunks | `gate3_chunks-e0158a095e836390` |
| Keyword baseline | `keyword_baseline-3bfd6d82e960fdac` |
| TF-IDF baseline | `tfidf_baseline-d830ae28570e4fdc` |
| Gate 3 validation evaluation | `gate3_validation_evaluation-2dfb1729d5a7f315` |

The notebook also prints the workflow SHA-256 `5ea7a6498c459677a70005d2319eddd49839fde5d505d0cfa3c6bc5dd227a9c9`. The SHA is calculated from normalized workflow code/configuration contents, not from an entire notebook including its outputs.

## Verification results recorded in the notebook

| Verification | Recorded result |
| --- | --- |
| Validation chunk inventory | **2,481 chunks, 82 contracts, 82 context groups** |
| Chunk text / settings / split checks | Assertions completed without a reported failure |
| Keyword reproduction | **24,810 scores** exactly matched committed predictions |
| TF-IDF reproduction | **24,646 unmasked margins** matched within tolerance; detections identical |
| Prediction contract | Both baselines passed with the same **24,810** `(chunk_id, category)` keys |
| Masking | **164 masked pairs** per baseline, excluded from performance calculations |
| Threshold reconstruction | Recorded pass for **all 10 categories** in both baselines |
| Metric consistency | Per-category confusion counts matched each baseline's committed validation report |
| Bootstrap reproducibility | Deterministic rerun test with `reps=200` passed; reported intervals use the configured 10,000 repetitions |
| Error selection | **1,464** FP/FN rows; **198** selected across **40** error groups; **396** reviewer-sheet rows |
| Separation of use | Notebook assertions enforce validation membership and restrict official-test mentions among workflow files |
| Authorization | **Not yet authorized**; drafts written to `reports/gate3_evaluation/` |

### Reproduced baseline comparison

These are **validation** outcomes on unmasked chunk–category pairs, not official-test results.

| Measure | Keyword | TF-IDF |
| --- | ---: | ---: |
| Macro-F1 | 0.672964 | **0.711664** |
| Micro-precision | 0.717269 | **0.762162** |
| Micro-recall | 0.665425 | **0.735469** |
| Micro-F1 | 0.690375 | **0.748578** |
| True positives | 893 | 987 |
| False positives | 352 | 308 |
| False negatives | 449 | 355 |
| True negatives | 22,952 | 22,996 |

The TF-IDF baseline has higher recorded validation macro-F1 and micro-F1 than the keyword baseline under this fixed evaluation protocol. This does not establish its official-test performance.

### Paired uncertainty intervals

The notebook's configured evaluation uses **10,000 context-group bootstrap repetitions**, seed `20260903`, resampling context groups with replacement and applying the **same resampled groups to both baselines**. Predictions and thresholds remain fixed. Its recorded 95% percentile intervals are:

| Metric | Keyword | TF-IDF | TF-IDF minus keyword |
| --- | --- | --- | --- |
| Macro-F1 | [0.626225, 0.715029] | [0.671976, 0.744558] | [0.000399, 0.073384] |
| Micro-F1 | [0.644478, 0.733230] | [0.717592, 0.777739] | [0.024822, 0.091333] |

These intervals describe the specified **validation resampling procedure**, not uncertainty about a future official-test population. The evaluation also computes per-category intervals and flags instability when a bootstrap repetition has no positive support.

### Error review evidence

The notebook builds complete FP/FN populations for both baselines and all ten categories. It selects up to **five** cases per `(baseline, category, error_type)` using deterministic SHA-256 ranking with seed `20260904`, prioritizing distinct context groups before filling any remaining slots. It tests repeatability, includes all **40** groups even when empty, and uses seed `20260905` to assign two different reviewers per selected case. The current notebook still has placeholder reviewer names in `REVIEWERS`; those must be replaced before team review.

## Files delivered by the notebook's export logic

The notebook's code writes these seven CSVs under `reports/gate3_evaluation/`. They are **expected output paths**, not independently verified files for this README.

| File | What it contains |
| --- | --- |
| `validation_rows.csv` | Row-level baseline scores, thresholds, detections, gold targets and masks, including masked rows; supports independent metric recalculation |
| `validation_category_results.csv` | Per-baseline, per-category confusion counts, metrics and support warnings |
| `validation_summary.csv` | Macro/micro summary metrics and pooled confusion counts |
| `validation_bootstrap_intervals.csv` | Per-baseline and paired-difference confidence intervals |
| `validation_error_population.csv` | Complete validation false-positive and false-negative population |
| `validation_error_groups.csv` | Population and selection counts for 40 baseline–category–error-type groups |
| `validation_error_review_sheet.csv` | Deterministically selected cases assigned to two reviewers |

The notebook also writes these metadata and authorization files:

| File | Purpose |
| --- | --- |
| `reports/gate3_evaluation/artifact_manifest.json` | Content hashes, row counts and columns of output CSVs; references to source bundles |
| `reports/gate3_evaluation/run_receipt.json` | Execution identity/time, code revision, environment, input and workflow hashes, run configuration and separation-of-use evidence |
| `reports/gate3_evaluation/official_test_authorization_draft.json` | Pre-filled **unsigned** JSON authorization draft |
| `reports/gate3_evaluation/official_test_authorization_draft.md` | Corresponding human-readable **unsigned** authorization draft |

The intended **signed** copies belong at `docs/authorization/official_test_authorization.json` and `docs/authorization/official_test_authorization.md`, after the required human review and completion. Their existence or approval is **not established** by the recorded notebook output.

## How to reproduce and verify

1. Check out the specific code revision corresponding to the run receipt. Use the project's documented dependency installation process and `requirements.txt`; the notebook does not itself provide one canonical installation command.
2. Ensure the input split manifest, chunk/label files, frozen baseline configurations, selected TF-IDF model, committed validation reports, and shared source modules above are available at the expected repository-relative paths.
3. Launch Jupyter from the repository root or `notebooks/`, open `notebooks/gate3_evaluation.ipynb`, and **Run All** in order. Confirm that all assertions pass.
4. Check that validation inventory, keyword/TF-IDF reproduction, prediction-contract checks, threshold reproduction, metrics and bootstrap/error-selection evidence agree with the results documented here. Compare the new run's recorded commit, code cleanliness, workflow hash and dependency-lock hash with the intended reviewed revision.
5. Inspect `reports/gate3_evaluation/validation_rows.csv` and independently recalculate the confusion counts and metrics from the unmasked rows. **A second teammate's independent recalculation is requested in the notebook but not evidenced by the recorded outputs.**
6. Inspect `artifact_manifest.json` against actual output file hashes and row/column inventories; review `run_receipt.json` for version, source revision, and environment provenance.
7. **Do not run the official test based solely on this report.** Complete and review both authorization documents, then rerun the notebook's authorization check against the same approved code, workflow and input hashes.

## Risks, limitations, and outstanding actions

- **Unsigned authorization:** The notebook printed `Not yet authorized`; it generated drafts only. Human approval, executor identity, authorization ID and authorization timestamp were not completed in the recorded run.
- **Independent review outstanding:** The notebook says a second teammate must independently recalculate validation metrics using `validation_rows.csv`, and the error-review sheet needs real reviewer assignments and completed review outcomes.
- **Validation-only estimates:** Thresholds were reconstructed using the saved validation data. Performance and bootstrap estimates are validation-only and should not be described as generalization to the official test.
- **Fixed choices:** Bootstrap resamples context groups while keeping scores, selected models and thresholds fixed. It does not re-train or re-select thresholds for each repetition.
- **One observed split:** The reported 82 context groups correspond to the saved validation split. Uncertainty is conditional on this split and the chosen evaluation design.
- **Dependence on upstream artifacts:** The evaluation assumes the saved chunk/label files, split manifest, keyword baseline, TF-IDF model and reports are the intended approved inputs; it checks multiple integrity conditions but does not recreate every upstream step.
- **Reproducibility tolerances:** Keyword equality is exact, whereas TF-IDF floating-point scores are compared within stated tolerances; preserving identical detections is checked separately.
- **Output status:** This README is a report generated from the *checked-in notebook and its stored outputs*. It is not an independently verified or signed Artifact Bundle and does not itself include snapshots, a portable Git bundle or a fresh verification receipt.

## Handoff summary

**Recorded result:** Both frozen baselines' validation predictions and metrics reproduce; the shared evaluation rules generate consistent paired intervals and a deterministic error-review practice set; the recorded validation macro-F1 is **0.672964** (keyword) versus **0.711664** (TF-IDF). **Current gate:** Obtain independent metric review, complete error-review preparations, verify the actual evidence files and run receipt, and secure a valid signed authorization before the one permitted official-test evaluation.
