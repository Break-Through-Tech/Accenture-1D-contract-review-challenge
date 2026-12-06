# Accenture 1D — Notebook Documentation

This README summarizes the purpose, methods, main results, and outputs of the notebooks and supporting Python scripts used in the contract review challenge. Results are taken from the saved notebook outputs; the notebooks do not need to be executed to understand the findings.

## Project overview

The project uses the Contract Understanding Atticus Dataset (CUAD) to detect the presence of 10 Core Categories in contract chunks. The workflow covers data validation, leakage-safe splitting, category selection, chunking, baseline development, transformer training, and reproducibility checks. Each category is a separate binary prediction target; the system does not provide a legal judgment.

### Main results at a glance

| Model | Validation macro-F1 | Micro-F1 | Micro-precision | Micro-recall |
| --- | ---: | ---: | ---: | ---: |
| Keyword baseline | 0.6730 | 0.6904 | 0.7173 | 0.6654 |
| TF-IDF + LinearSVC | 0.7117 | 0.7486 | 0.7622 | 0.7355 |
| ModernBERT Candidate A (selected transformer) | 0.7638 | 0.8083 | 0.8325 | 0.7854 |
| ModernBERT Candidate B (class-weighted) | 0.7675 | 0.8056 | 0.8212 | 0.7906 |

All values above are validation results, not official-test results. Keyword and TF-IDF results were reproduced by the Gate 3 evaluation and independent metric check. The transformer results come from the separate October training notebook; Candidate A was selected despite Candidate B's slightly higher macro-F1 because of its higher micro-F1 and precision and fewer false positives. Thresholds were selected on validation data, so these results should not be interpreted as independent test estimates.

## Notebook index

| File | Purpose |
| --- | --- |
| [01_EDA.ipynb](./01_EDA.ipynb) | Dataset exploration and annotation integrity |
| [create_split.ipynb](./create_split.ipynb) | Frozen train/validation split |
| [review_bundles.ipynb](./review_bundles.ipynb) | Core Category selection and excerpt review |
| [gate3_chunking.ipynb](./gate3_chunking.ipynb) | Chunking comparison and label construction |
| [keyword_baseline.ipynb](./keyword_baseline.ipynb) | Rule-based baseline |
| [tf_idf_baseline.ipynb](./tf_idf_baseline.ipynb) | TF-IDF and linear SVM baseline |
| [gate3_evaluation.ipynb](./gate3_evaluation.ipynb) | Baseline evaluation and reproducibility |
| [gate3_independent_metric_check.ipynb](./gate3_independent_metric_check.ipynb) | Independent metric recalculation |
| [october_transformer_colab.ipynb](./october_transformer_colab.ipynb) | ModernBERT training and candidate selection |
| [candidate_a_validation_inference.ipynb](./candidate_a_validation_inference.ipynb) | Frozen transformer inference |
| [text_normalization.py](./text_normalization.py) | Shared text normalization |
| [evaluation.py](./evaluation.py) | Shared evaluation rules |

## 1. Exploratory Data Analysis — `01_EDA.ipynb`

**Description.** Flattens the training-approved CUAD JSON into question-, contract-, and span-level tables. Examines category frequency, class imbalance, contract lengths, category co-occurrence, annotation density, duplicate contexts, and source-text integrity.

**Main outcomes.**

| Measure | Result |
| --- | ---: |
| Contracts / documents | 408 |
| Unique context groups | 407 |
| Categories | 41 |
| Raw QA records | 22,450 |
| Contract-category annotation sets | 16,728 |
| Annotated spans | 11,180 |
| Invalid or mismatched spans | 0 |
| Median / mean contract length (words) | 5,358 / 8,045 |
| Contract length range (words) | 170–45,650 |
| Mean spans per contract | 27.4 |
| Mean positive categories per contract | 13.4 |
| Mean spans per 1,000 words | 6.0 |

- One pair of contracts has identical full text. Both records are retained and grouped to prevent train/validation leakage.
- 37 of 41 categories meet the 20-positive-contract support minimum. The four below it are Affiliate License-Licensor (17), Price Restrictions (15), Unlimited/All-You-Can-Eat-License (14), and Source Code Escrow (12).
- The long-tailed document lengths and uneven category support motivate chunking and careful category selection.

**Outputs.** Exploratory tables, plots, span-integrity checks, and an anomaly log displayed in the notebook.

## 2. Frozen Data Split — `create_split.ipynb`

**Description.** Validates the training-approved data and produces a reproducible 80/20 split using iterative multilabel stratification at the context-group level, with fixed seed `20260901`. Identical contract texts are grouped using hashes before splitting. Official-test data is not loaded.

**Main outcomes.**

- All 408 contracts have 41 unique annotation sets; all 22,450 QA IDs and 408 titles are unique.
- All 11,180 spans pass integrity checks. No exact duplicate span records were found; 2,009 overlapping or nested span pairs were identified and retained.
- Training: **326 contracts (79.9%)**; validation: **82 contracts (20.1%)**.
- Contract overlap and context-group overlap between splits: **0**.
- Document-length variation, short documents, low annotation counts, and rare categories were reviewed and retained.

**Outputs.** `data/splits/`: `split_manifest.csv`, `train.json`, `validation.json`, `split_verification.json`; training-profile tables, figures, and anomaly log in `reports/`.

**Decision.** Preserve the frozen split and seed for all subsequent experiments; do not regenerate the split to improve scores.

## 3. Core Categories and Review Bundles — `review_bundles.ipynb`

**Description.** Selects and groups categories using training-only data. Considers positive contract/context-group support, class balance, answer length variation, semantic similarity, and near-duplicate categories. Representative positive and realistic hard-negative excerpts are ranked using characteristic-term scores and TF-IDF cosine similarity, with length and boundary filters and manual review.

**Main outcomes.** Five proposed Review Bundles define the 10 Core Categories:

| Bundle | Categories |
| --- | --- |
| Assignment and Control | Anti-Assignment; Change Of Control |
| Contract Term and Renewal | Expiration Date; Renewal Term |
| Licensing | License Grant; Non-Transferable License |
| Trade Restraint | Exclusivity; Non-Compete |
| Liability | Cap On Liability; Uncapped Liability |

- The selection prioritizes at least 20 positive training contracts and 20 positive context groups.
- Each category has five positive and five hard-negative excerpts: **50 positives + 50 hard negatives = 100 examples** total.
- Manual review checks readability, relevance, duplication, and ambiguity; weak examples are replaced where necessary.
- Categories within a bundle remain separate prediction targets.

**Outputs.** `data/cuad/gate2_excerpt_review.csv` (100 rows, including blank independent-review decision and notes fields).

## 4. Chunking Evaluation — `gate3_chunking.ipynb`

**Description.** Compares fixed-window chunking methods using source text only to generate chunks. A chunking token is a contiguous non-whitespace sequence, not a ModernBERT subword token. Original character offsets are preserved for annotation alignment. A fully contained annotation produces a positive label; partial-only overlap produces a masked pair rather than a misleading positive or negative.

**Main outcomes.** Training comparison across 2,695 annotated Core Category spans:

| Chunk size / overlap | Chunks | Fully covered spans | Lost positives |
| --- | ---: | ---: | ---: |
| 512 / 0 | 5,280 | 2,403 | 292 |
| 512 / 128 | 6,875 | 2,675 | 20 |
| 512 / 256 | 10,076 | 2,693 | 2 |
| 512 / 384 | 19,650 | 2,694 | 1 |
| **768 / 512** | **9,765** | **2,695** | **0** |

A lost positive is an annotation that is not fully contained in any chunk. Increasing overlap improves coverage, but even 512/384 misses a span. The remaining difficult example is a 479-token Non-Compete annotation near a boundary.

**Selected configuration:** `gate3_chunking_v1`, 768-token chunks, 512-token overlap, 256-token step. It preserves every positive span in both splits, at the cost of additional processing relative to lower-overlap candidates.

| Approved output | Training | Validation |
| --- | ---: | ---: |
| Chunks | 9,765 | 2,481 |
| Chunk-category pairs | 97,650 | 24,810 |
| Masked pairs | 699 | 164 |
| Lost positives | 0 | 0 |

The selected training configuration has 596 boundary-split spans. Boundary splits do not necessarily imply lost positives because overlapping chunks may contain the same annotation in full. Integrity checks verify unique chunk IDs, binary targets and masks, and exactly 10 category rows per chunk.

**Outputs.** `data/gate3/`: `train_chunks_768_512.csv`, `validation_chunks_768_512.csv`, `train_chunk_labels_768_512.csv`, `validation_chunk_labels_768_512.csv`.

## 5. Keyword Baseline — `keyword_baseline.ipynb`

**Description.** Documents a hand-written detector using 184 frozen rule IDs for the 10 categories. Evidence groups use anchors (+2), supporting evidence (+1), counterevidence (-1), group-max aggregation, and a score floor of zero. Rules may include vetoes. Each category has its own integer detection threshold selected on unmasked validation pairs by highest F1, then higher recall, then lower threshold.

**Main outcomes.**

- Macro-F1: **0.6730**; micro-F1: **0.6904**; micro-precision: **0.7173**; micro-recall: **0.6654**.
- Non-Transferable License has strong F1 (0.911); overlapping categories and paraphrased clauses cause errors.
- Change Of Control versus Anti-Assignment and Uncapped versus Cap On Liability are identified as confusion patterns.
- Renewal Term, Cap On Liability, and Expiration Date lose recall on wording or fragments not covered by the rules.
- Frozen rule and prediction hashes match their recorded values; no rule was changed after viewing validation results.

**Outputs.** `configs/keyword_rules_v1.json`, `configs/keyword_freeze_v1.md`, `configs/keyword_thresholds_v1.json`; predictions (24,810 rows), match evidence, decision tables, threshold search, metrics, and `weak_behavior.md` in `reports/keyword_baseline/`.

## 6. TF-IDF Baseline — `tf_idf_baseline.ipynb`

**Description.** Normalizes approved chunk text, fits a shared TF-IDF vectorizer only on training text, and trains one `LinearSVC` per category for each of six configurations. Masked pairs are excluded from category training and validation metrics. Thresholds are selected separately per category using validation F1, recall, and lower-threshold tie-breaking.

**Main outcomes.**

| `min_df` | `C` | Macro-F1 | Micro-F1 |
| ---: | ---: | ---: | ---: |
| **2** | **10.0** | **0.7117** | **0.7486** |
| 5 | 10.0 | 0.7108 | 0.7421 |
| 5 | 1.0 | 0.7059 | 0.7360 |
| 2 | 1.0 | 0.7058 | 0.7395 |
| 5 | 0.1 | 0.6769 | 0.7113 |
| 2 | 0.1 | 0.6698 | 0.7020 |

- All six configurations completed without failed classifiers or all-positive category predictions.
- Vocabulary size: 429,844 features for `min_df=2` and 160,988 for `min_df=5`.
- The selected configuration is **`min_df=2`, `C=10.0`**, with micro-precision **0.7622** and micro-recall **0.7355**.
- Strong categories include Anti-Assignment (F1 0.8485) and License Grant (0.8209); Non-Compete (0.5098) and Change Of Control (0.5205) remain difficult.
- A scorer reconstructed from the exported arrays reproduces validation margins within tolerance and identical detections for all 10 categories.

**Outputs.** `reports/tf_idf_baseline/`: `config_summary.csv`, `category_results.csv`, `threshold_searches.csv`, `validation_margins.csv`, `failures.csv`, `selected_model.npz`, and `selected_model.json`. The saved model contains vocabulary, IDF, coefficients, intercepts, categories, and thresholds; no pickle/joblib serialization is required.

## 7. Gate 3 Baseline Evaluation — `gate3_evaluation.ipynb`

**Description.** Rebuilds the frozen keyword and TF-IDF scorers from committed files, scores validation text without labels, and joins predictions to gold labels only for evaluation. Verifies chunk text hashes, prediction keys, finite scores, category thresholds, and detection consistency. Uses the shared rules in `evaluation.py`.

**Main outcomes.**

- Both baselines cover the same 2,481 validation chunks (82 contracts/context groups), with 24,810 predictions each. After excluding 164 masked pairs per baseline, 24,646 pairs per baseline enter metrics.
- All keyword scores match committed predictions exactly; unmasked TF-IDF margins reproduce within tolerance, with identical detections. All 10 thresholds reproduce for both baselines.

| Baseline | TP | FP | FN | TN | Macro-F1 | Micro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Keyword | 893 | 352 | 449 | 22,952 | 0.6730 | 0.6904 |
| TF-IDF | 987 | 308 | 355 | 22,996 | 0.7117 | 0.7486 |

Paired bootstrap resampling uses 10,000 repetitions at the context-group level, keeping thresholds fixed.

| Metric | Keyword 95% interval | TF-IDF 95% interval | TF-IDF minus keyword 95% interval |
| --- | --- | --- | --- |
| Macro-F1 | [0.6262, 0.7150] | [0.6720, 0.7446] | [0.0004, 0.0734] |
| Micro-F1 | [0.6445, 0.7332] | [0.7176, 0.7777] | [0.0248, 0.0913] |

- 1,464 validation errors were identified; 198 were selected across 40 baseline/category/error-type groups, producing 396 independent review rows (two reviewers per case).
- The saved run writes official-test authorization drafts and explicitly reports **not yet authorized**. It hashes the official source file without parsing its contents; it does not report official-test metrics.

**Outputs.** `reports/gate3_evaluation/`: validation row-level results, category metrics, summary, bootstrap intervals, error population/groups/review sheet, `artifact_manifest.json`, `run_receipt.json`, and official-test authorization drafts (`.json` and `.md`).

## 8. Independent Metric Check — `gate3_independent_metric_check.ipynb`

**Description.** Independently recalculates confusion counts, precision, recall, micro-F1, and category-level/macro-F1 from the saved Gate 3 validation row-level results, excluding masked rows.

**Main outcomes.**

- Input: 49,620 rows across the two baselines; 49,292 usable rows after excluding 328 masked pairs.
- Keyword: macro-F1 **0.6730**, micro-F1 **0.6904**, TP/FP/FN/TN = 893/352/449/22,952.
- TF-IDF: macro-F1 **0.7117**, micro-F1 **0.7486**, TP/FP/FN/TN = 987/308/355/22,996.
- The independently calculated counts and metrics agree with the saved Gate 3 evaluation results.

**Outputs.** Recalculated metric tables displayed in the notebook; input is `reports/gate3_evaluation/validation_rows.csv`.

## 9. ModernBERT Transformer — `october_transformer_colab.ipynb`

**Description.** Fine-tunes ModernBERT-base as a multi-label classifier with 10 independent outputs per chunk. Uses the frozen 768/512 chunk datasets and mask-aware binary cross-entropy to exclude partial-only annotation overlaps from the loss. Compares unweighted Candidate A with positive-class-weighted Candidate B using the same architecture, data, seed, optimizer, and three-epoch training budget. The encoder and classification head are fully trainable (149,612,554 parameters).

**Main outcomes.**

| Validation loss | Candidate A | Candidate B |
| --- | ---: | ---: |
| Epoch 1 | **0.0801** | 0.2512 |
| Epoch 2 | 0.0806 | 0.1047 |
| Epoch 3 | 0.0836 | **0.0881** |
| Selected checkpoint | Epoch 1 | Epoch 3 |

The best checkpoint for each candidate is selected by its own validation loss. Because the losses use different weighting schemes, their absolute values are not directly comparable. Category-specific thresholds are then selected on unmasked validation pairs using F1, recall, and lower-threshold tie-breaking.

| Validation metric | Candidate A | Candidate B |
| --- | ---: | ---: |
| Macro-F1 | 0.7638 | **0.7675** |
| Micro-F1 | **0.8083** | 0.8056 |
| Micro-precision | **0.8325** | 0.8212 |
| Micro-recall | 0.7854 | **0.7906** |
| True positives | 1,054 | 1,061 |
| False positives | **212** | 231 |
| False negatives | 288 | **281** |

| Category | Candidate A F1 | Candidate B F1 |
| --- | ---: | ---: |
| Anti-Assignment | 0.9073 | 0.8988 |
| Change Of Control | 0.5098 | 0.5584 |
| Expiration Date | 0.8702 | 0.8673 |
| Renewal Term | 0.9007 | 0.8533 |
| License Grant | 0.8737 | 0.8747 |
| Non-Transferable License | 0.9012 | 0.8757 |
| Exclusivity | 0.6498 | 0.6810 |
| Non-Compete | 0.5532 | 0.6043 |
| Cap On Liability | 0.8440 | 0.8440 |
| Uncapped Liability | 0.6277 | 0.6173 |

Class weighting improves Change Of Control, Exclusivity, and Non-Compete most clearly, but reduces F1 for Renewal Term and Non-Transferable License. Candidate B finds seven additional true positives at the cost of 19 additional false positives.

**Decision.** Freeze **Candidate A (unweighted)** as the selected transformer, prioritizing higher micro-F1, higher precision, and fewer false positives over the small macro-F1 improvement from weighting.

**Outputs.** The Colab notebook saves `selected_transformer_candidate_a/` in Google Drive (`Accenture_October_Transformer/`), containing `model.safetensors`, `config.json`, `tokenizer.json`, `tokenizer_config.json`, `thresholds.json`, `category_order.json`, and `metadata.json`. The package files are hashed. A label-free scorer is successfully tested on two chunks (20 finite scores, 10 per chunk).

## 10. Candidate A Validation Inference — `candidate_a_validation_inference.ipynb`

**Description.** Loads the frozen Candidate A package and approved validation chunks in Colab. Uses GPU inference, batch size 8, maximum model token length 4,096, sigmoid probabilities, and the frozen category thresholds. No gold labels are required for scoring.

**Main outcomes.**

- All **2,481 validation chunks** were scored, producing **24,810 prediction rows** (10 per chunk).
- All scores are finite, and the detection check confirms `detection == int(score >= threshold)`.
- Predictions preserve chunk identifiers, source offsets, configuration, text hashes, category, score, threshold, and detection.
- The prediction CSV is hashed with SHA-256 for artifact identification.
- This is an inference/export notebook, not a new training run or an independent metric evaluation.

**Outputs.** Google Drive: `Accenture_October_Transformer/validation_artifacts/candidate_a_validation_predictions.csv`. The exported binary column is named `detection`; the Gate 3 baseline evaluation helper expects a Boolean column named `detected`, so an explicit schema conversion would be needed if integrating this CSV with that helper.

## Supporting Python scripts

### 11. Shared Text Normalization — `text_normalization.py`

**Description.** Implements `normalize_text(text)` for consistent keyword and TF-IDF preprocessing.

The four operations are Unicode NFKC normalization, Unicode case folding, explicit curly-quote/dash mapping, and collapse of whitespace runs into a single space.

**Main outcome.** Provides a common deterministic normalization function; this script does not train a model or report standalone evaluation metrics. It returns normalized text rather than producing a data file. Original source text and offsets remain important for chunk/annotation alignment.

### 12. Shared Evaluation Rules — `evaluation.py`

**Description.** Defines the locked evaluation functions used by the Gate 3 validation workflow and intended for the authorized official-test workflow. Operates on one row per baseline, chunk, and category, with targets, masks, detections, contract titles, and context-group IDs.

**Main functionality.**

- Validates prediction keys, category coverage, finite scores, threshold consistency, and one-to-one label joins.
- Excludes masked pairs and computes confusion counts, per-category precision/recall/F1, macro-F1, and pooled micro metrics (zero for undefined denominators).
- Flags gold or predicted support below 20 context groups and identifies zero-support categories.
- Computes paired 95% bootstrap intervals over context groups (10,000 repetitions; seed `20260903`).
- Selects up to five false positives or false negatives per baseline/category/error-type group using deterministic SHA-256 ranking, prioritizing distinct context groups (seed `20260904`).
- Assigns two different reviewers per selected case and prepares independent review sheets (seed `20260905`).
- Defines error-review cause categories and verifies agreement between Markdown and JSON official-test authorization fields.

**Main outcome.** Centralizes evaluation rules so downstream workflows use consistent metrics, uncertainty estimates, error sampling, and authorization checks. The validation results demonstrating these functions are reported in `gate3_evaluation.ipynb`; the script itself has no standalone experimental result.

## Reproducibility and scope

- Use the frozen train/validation split, approved chunking configuration, and saved model/rule artifacts.
- Fit models and vocabularies using training data only; use validation for checkpoint/configuration/threshold selection as documented.
- Exclude masked pairs from metrics and preserve the original annotation offsets.
- The saved Gate 3 evaluation and independent metric check cover keyword and TF-IDF only. The transformer is documented separately; a combined official-test evaluation is not established by these files.
- Paths in this README assume the original repository filenames without browser-download suffixes such as `(1)` and `(2)`. Colab model paths refer to Google Drive artifacts, not necessarily files committed to GitHub.
