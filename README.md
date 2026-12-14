# Contract Review Challenge: Clause Detection and Risk Triage on CUAD

Break Through Tech AI Studio × Accenture. We built a pipeline that splits commercial contracts into chunks and detects which of ten legal clause categories each chunk contains (multi-label), as the first step toward Low / Medium / High risk triage for each contract.

---

### 👥 **Team Members**

| Name              | GitHub                                                 | Contribution                                                                                                                                                              |
| ----------------- | ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Adriana Soldat    | [@adrianasoldat](https://github.com/adrianasoldat)     | EDA, data validation, finalizing 10 core categories, chunking methods, independent metric check, official-test authorization, testing and implementing transformer models |
| Annabel Wang      | [@wang-annabel](https://github.com/wang-annabel)       | EDA, initial review bundles, finding representative spans, text normalization, TF-IDF baseline, keyword and TF-IDF validation evaluation, end-to-end pipeline             |
| Mary-kate Laibhen | [@mlaibhen2024-ui](https://github.com/mlaibhen2024-ui) | Training data validation, creating train-validation split, normalizing baseline and transformer evaluation models, anomaly analysis                                       |
| Mahir Rana        | [@mahir-rana](https://github.com/mahir-rana)           | Keyword baseline: rules, scorer, decision tables, freeze, evaluation, weak-behavior write-up                                                                              |

---

## 🎯 **Project Highlights**

- Detects 10 core CUAD clause categories in contract chunks as a multi-label classification task.
- Built three detectors on the same frozen split and chunks:

  | Model                                  | Validation macro-F1 |  Micro-F1 | Precision |    Recall |
  | -------------------------------------- | ------------------: | --------: | --------: | --------: |
  | Keyword rules (`keyword_rules_v1`)     |               0.673 |     0.690 |     0.717 |     0.665 |
  | TF-IDF + LinearSVC (`min_df=2, C=10`)  |               0.712 |     0.749 |     0.762 |     0.735 |
  | ModernBERT-base, candidate A (October) |           **0.764** | **0.808** | **0.833** | **0.785** |

- The TF-IDF model is saved as plain NumPy arrays with SHA-256 hashes, and reloading it reproduces the same scores.
- Gate rules prevent data leakage: the official test set is never used during development, and the split, chunking, and keyword rules are frozen and recorded by hash.

---

## 👩🏽‍💻 **Setup and Installation**

The team runs notebooks locally (VS Code or Jupyter). The only exception is the transformer notebook, which needs a GPU.

```bash
git clone https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge.git
cd Accenture-1D-contract-review-challenge
python -m venv .venv            # Python 3.12
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The CUAD v1 data is already in [data/cuad/](data/cuad/). See [data/cuad/README.md](data/cuad/README.md) for its format.

Run the notebooks in [notebooks/](notebooks/) from top to bottom. They check their own results with `assert` statements, and there is no separate test suite. Pipeline order:

| Step                     | Notebook / script                                                                                                                                  | Output                                                                           |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| 1. EDA                   | [01_EDA.ipynb](notebooks/01_EDA.ipynb)                                                                                                             | `data/cuad/cleaned_train_df.csv`, [anomaly_log.csv](anomaly_log.csv)             |
| 2. Frozen split          | [create_split.ipynb](notebooks/create_split.ipynb)                                                                                                 | [data/splits/](data/splits/)                                                     |
| 3. Core categories       | [review_bundles.ipynb](notebooks/review_bundles.ipynb)                                                                                             | `data/cuad/gate2_excerpt_review.csv`                                             |
| 4. Chunking              | [gate3_chunking.ipynb](notebooks/gate3_chunking.ipynb)                                                                                             | [data/gate3/](data/gate3/)                                                       |
| 5. Keyword baseline      | [keyword_baseline.ipynb](notebooks/keyword_baseline.ipynb) + [src/keyword_baseline/](src/keyword_baseline/)                                        | [reports/keyword_baseline/](reports/keyword_baseline/)                           |
| 6. TF-IDF baseline       | [tf_idf_baseline.ipynb](notebooks/tf_idf_baseline.ipynb)                                                                                           | [reports/tf_idf_baseline/](reports/tf_idf_baseline/)                             |
| 7. Validation evaluation | [gate3_evaluation.ipynb](notebooks/gate3_evaluation.ipynb), [gate3_independent_metric_check.ipynb](notebooks/gate3_independent_metric_check.ipynb) | [reports/gate3_evaluation/](reports/gate3_evaluation/)                           |
| 8. Transformer           | [october_transformer_colab.ipynb](notebooks/october_transformer_colab.ipynb)                                                                       | [configs/Accenture_October_Transformer/](configs/Accenture_October_Transformer/) |
| 9. Classify contracts    | [src/transformer_pipeline/classify.py](src/transformer_pipeline/classify.py) (see below)                                                           | chunk scores + contract summary CSV                                              |

You can also run the keyword scripts from the repo root, for example:

```bash
python -m src.keyword_baseline.score_chunks --chunks data/gate3/validation_chunks_768_512.csv --out-prefix reports/keyword_baseline/validation
python -m src.keyword_baseline.evaluate
```

Rules for contributors (the frozen split, no use of the official test set, no hand-editing of generated files) are in [AGENTS.md](AGENTS.md).

### Classifying a contract with the transformer

[src/transformer_pipeline/classify.py](src/transformer_pipeline/classify.py) runs the frozen ModernBERT candidate A on new text. It splits a contract into the frozen 768/512 chunks, scores each chunk for all 10 categories, and summarizes the results for each contract.

**1. Get the weights.** The weights file (`model.safetensors`, about 600 MB) is not in Git. Download it from the team Google Drive (`https://drive.google.com/file/d/1_4kYr_40tnRtt6nhu5yJIik_mOWFovqn/view?usp=sharing`) and place it at:

```
configs/Accenture_October_Transformer/selected_transformer_candidate_a/model.safetensors
```

The script checks every file in the package against [file_hashes.json](configs/Accenture_October_Transformer/selected_transformer_candidate_a/file_hashes.json) before loading it.

**2. Check the setup:**

```bash
python -m src.transformer_pipeline.classify --self-check
```

This confirms that the chunker reproduces the committed validation chunks, and that the model reproduces the committed Colab scores for 20 validation chunks.

**3. Classify a contract.** Run the script on a plain-text contract (UTF-8 `.txt`) or on a Gate 3 chunk CSV:

```bash
python -m src.transformer_pipeline.classify --text-file src/transformer_pipeline/samples/full_contract.txt --out scores.csv
python -m src.transformer_pipeline.classify --chunks data/gate3/validation_chunks_768_512.csv --out reports/transformer/validation_scores.csv
```

It writes two files and prints each contract's predicted categories:

| Output                        | Contents                                                                                                                                                                |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scores.csv`                  | One row per chunk × category: `chunk_id, char_start, char_end, category, score, threshold, margin, predicted`                                                            |
| `scores_contract_summary.csv` | One row per contract × category: the score of the highest-scoring chunk, and that chunk's `chunk_id` and character range, which show where to look in the contract |

```
full_contract
  Cap On Liability: 1.000 (threshold 0.516, best chunk 0002, chars 3315-8216)
  Anti-Assignment: 0.999 (threshold 0.406, best chunk 0008, chars 13050-17234)
  ...
```

How to read the output:

- `score` is the model's sigmoid output. It is not a calibrated probability.
- A category is predicted when its score reaches that category's own threshold, chosen on validation. The thresholds range from 0.03 to 0.80, so compare `margin` (score minus threshold) across categories, not raw scores.
- The contract summary applies the chunk thresholds to the highest chunk score. This decision has not been validated at the contract level.
- Scoring takes about 1 second per chunk on CPU, which is about 10 seconds for a short contract.

[src/transformer_pipeline/samples/](src/transformer_pipeline/samples/) has validation-split examples to try, with one category, two categories, no core category, and a full contract. Its [README](src/transformer_pipeline/samples/README.md) lists the annotated categories you should expect for each. Do not run the script on official-test contracts: the test authorization covers only the two baselines.

---

## 🏗️ **Project Overview**

Legal and procurement teams spend a lot of time reading contracts to find terms that create risk, such as assignment limits, missing liability caps, or non-compete obligations. Accenture asked us to build an explainable first-pass triage tool: find the clauses that matter, rate their risk, and point reviewers to the contracts that need attention first.

Milestones:

- **September:** data understanding, a frozen split, chunking, and keyword and TF-IDF baselines (Gates 1–4).
- **October:** fine-tune a transformer and compare it with the baselines.
- **November:** risk scoring and the end-to-end pipeline.

The full scope is in [Challenge-Project-Overview.md](Challenge-Project-Overview.md). Gate checklists and definitions are in [docs/coach/](docs/coach/).

---

## 📊 **Data Exploration**

**Dataset:** [CUAD v1](https://www.atticusprojectai.org/cuad) has 510 commercial contracts with expert annotations for 41 clause categories, in SQuAD-style JSON. The training file contains 408 contracts, 16,728 annotation sets, and 11,180 answer spans.

**Split:** we split the 408 training contracts 80/20 into training and validation. The split is grouped by contract text (so duplicate contracts stay together), stratified across labels, and uses seed `20260901`. It is frozen. The 102 official-test contracts are held out.

**Core categories:** we chose 10 categories in 5 review bundles.

| Bundle                    | Categories                              |
| ------------------------- | --------------------------------------- |
| Assignment and Control    | Anti-Assignment, Change Of Control      |
| Contract Term and Renewal | Expiration Date, Renewal Term           |
| Licensing                 | License Grant, Non-Transferable License |
| Trade Restraint           | Exclusivity, Non-Compete                |
| Liability                 | Cap On Liability, Uncapped Liability    |

**Chunking:** contracts are much longer than a model's input limit. We use 768-token chunks with a 512-token overlap. This was the only configuration we compared that lost no positive annotations. Each chunk gets one label per category: `target=1` if an annotated span lies fully inside the chunk, and `mask=1` if a span only partly overlaps the chunk. Masked rows are left out of training and scoring.

**Text normalization:** the keyword and TF-IDF models share one function, [text_normalization.py](notebooks/text_normalization.py), which applies NFKC, casefolding, ASCII quotes and dashes, and whitespace collapsing.

Data issues we found are logged in [anomaly_log.csv](anomaly_log.csv).

### EDA insights

![Histogram of training contract lengths in characters, log scale](reports/figures/training_document_lengths.png)

_Figure 1. Training contract lengths (log scale)._ Most training contracts are between about 10,000 and 150,000 characters, and the longest are over 300,000. That is far beyond what any model can read in one pass, so chunking is required. Because lengths vary by more than 100×, a long contract produces many more chunks than a short one and carries more weight in chunk-level metrics.

![Number of training and validation contracts with at least one annotated span, for each of the 41 CUAD categories](reports/figures/training_validation_category_support.png)

_Figure 2. Contracts with at least one annotated span, per category (train vs. validation)._

- **Support is very uneven.** Metadata categories (Document Name, Parties, Agreement Date) appear in almost every contract, while some categories appear in fewer than 15. We chose core categories that are both relevant to risk and frequent enough to train and evaluate on.
- **Our core categories still range widely:** Anti-Assignment appears in 235 training contracts, but Change Of Control, Non-Compete and Uncapped Liability each appear in fewer than 80. These rarer categories later turned out to be the hardest to detect.
- **The split is balanced.** Each category's validation count is roughly a quarter of its training count, so the stratified split kept label ratios similar across the two sets.
- **Positives are sparse at chunk level.** A clause usually takes up a small part of a contract, so most chunk–category pairs are negative. This is why we report precision, recall and F1 rather than accuracy, and why thresholds are tuned for each category.

---

## 🧠 **Model Development**

- **Keyword baseline:** 184 hand-written evidence rules ([configs/keyword_rules_v1.json](configs/keyword_rules_v1.json)). A matching anchor adds 2 to a chunk's score, a support term adds 1, and counter-evidence subtracts 1. A per-category threshold is then chosen on validation. The rules were frozen before validation was scored ([configs/keyword_freeze_v1.md](configs/keyword_freeze_v1.md)).
- **TF-IDF baseline:** one vectorizer fitted on training chunks only, using unigrams and bigrams with sublinear TF. It feeds one `LinearSVC(class_weight="balanced")` per category. We searched a grid of `min_df ∈ {2,5}` × `C ∈ {0.1,1,10}`, and each category's threshold maximizes validation F1.
- **Transformer:** `answerdotai/ModernBERT-base` fine-tuned with a multi-label BCE loss. Settings: max length 4,096, effective batch size 8, learning rate 3e-5, 3 epochs, seed 42. Two candidates were pre-registered, unweighted (A) and class-weighted (B) loss, and we selected A for its higher micro-F1, higher precision, and lower validation loss. The repo stores its config, tokenizer, and thresholds. The model weights are not stored here.

**Why these three models.** We wanted an explainable floor, a strong cheap statistical baseline, and a model that reads context, all scored on the same frozen split and chunks so the comparison is fair.

| Model           | Why we chose it                                                                                                                        | Pros                                                       | Cons                                                                     |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------------------------ |
| Keyword rules   | Every prediction points to the exact words that triggered it, which legal reviewers can check. It sets the floor for the other models. | Fast, interpretable, easy to implement, no training needed | Lowest scores; misses clauses phrased in unexpected ways                 |
| TF-IDF + SVM    | The standard strong baseline for text classification. It learns its own features from the training chunks.                             | Fast, efficient, no manual rules                           | Limited understanding of context; struggles with complex legal language  |
| ModernBERT-base | Small enough to fine-tune on one GPU, and reads up to 4,096 tokens at once, so a whole 768-token chunk fits easily.                    | Best scores; understands context and varied wording        | Computationally expensive, less interpretable, weights too large for Git |

---

## 📈 **Results & Key Findings**

The validation results above are scored on 24,810 chunk–category pairs, with masked rows removed. Per-category results and bootstrap intervals are in [reports/gate3_evaluation/](reports/gate3_evaluation/).

- The transformer is better than both baselines on every summary metric, and its precision gain is the largest.
- With keyword rules, the hardest categories are **Change Of Control** (F1 0.45), **Non-Compete** (0.48), and **Exclusivity** (0.57). Their wording overlaps with nearby clause types, and they have few positive contracts. Weak behavior is recorded in [weak_behavior.md](reports/keyword_baseline/weak_behavior.md), and the rules were not tuned after freezing.
- Non-Transferable License is the easiest category (keyword F1 0.91).
- One official-test evaluation of the keyword and TF-IDF baselines has been authorized ([authorization draft](reports/gate3_evaluation/official_test_authorization_draft.md)). Its results are not in this repo yet.

---

## 💬 **Discussion and Reflection**

**What worked**

- **Freezing decisions before scoring.** We froze the split, the chunking method and the keyword rules, and recorded each by hash, before looking at validation results. This kept the comparison honest: no model was tuned on the data it was scored on, and an independent notebook recomputed the same metrics.
- **Choosing chunking by measurement.** We compared chunk sizes by how many annotated clauses each one cut in half. 768/512 was the only setting that lost none, so every positive label survived into training and evaluation.
- **Learned models beat hand-written rules.** TF-IDF improved on the keyword rules without any manual rule writing, and ModernBERT improved again (+0.09 macro-F1 over keywords). Its largest gain was in precision (0.833 vs. 0.717 for keywords), so it raises far fewer false alarms.

**What didn't work, and why**

- **Keyword rules on overlapping categories.** Change Of Control, Non-Compete and Exclusivity use the same words as nearby clauses ("assign", "compete", "exclusive"). Keywords can't tell them apart, and these categories also have the fewest training contracts.
- **Class weighting didn't help the transformer.** Candidate B, which weighted the rare positive class more heavily, did not beat the unweighted candidate A, so we kept A.
- **Practical limits of the transformer.** It needed a Colab GPU to train, its weights are too large for Git, and its scores are not calibrated probabilities. This makes it harder to reproduce and explain than the baselines.

---

## 🚀 **Next Steps**

- Build risk scoring with the buyer-side risk labels in [data/risk/](data/risk/). These are research-derived weak labels, not legal judgments, and the High class has very few examples.
- Combine clause-level risk into a contract-level triage score
- Expand model to classify more categories

---

## 📝 **License**

This project is not released under an open-source license; the code was written for the Break Through Tech AI Studio × Accenture challenge. The CUAD v1 dataset is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

---

## 📄 **References**

- Hendrycks, D., Burns, C., Chen, A., & Ball, S. (2021). _CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review._ NeurIPS Datasets and Benchmarks.
- Warner, B., et al. (2024). _Smarter, Better, Faster, Longer: A Modern Bidirectional Encoder for Fast, Memory Efficient, and Long Context Finetuning and Inference_ (ModernBERT).

---

## 🙏 **Acknowledgements**

Thanks to our Break Through Tech AI Studio coach Beth Parnell, and our Challenge Advisor Tate Arevalo, and to Accenture for hosting the challenge.
