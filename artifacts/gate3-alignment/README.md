# Gate 3.1 — Evaluation Alignment Verification

## 1. Outcome

This work verifies evaluation alignment between the September keyword baseline, September TF-IDF baseline, and October ModernBERT Candidate A transformer.

The September baseline verification checks passed. October transformer alignment was previously verified during a notebook session, but independent reproduction remains pending.

**Status:** Partially verified; outstanding transformer reproducibility requirements.

## 2. Objective

Ensure that all three models use consistent validation evaluation units, including:

- Chunk-category identifiers
- Ground-truth targets
- Evaluation masks
- Category names
- Validation source text
- Document titles
- Context-group identifiers

No model retraining or threshold retuning was performed during this work.

## 3. Source Provenance

- Source commit: `799cf116cba44c6c87444d3b70f9191720d6fdc5`
- Implementation commit (abbreviated): `b972e9e`
- Implementation: `notebooks/gate3_alignment_check.ipynb`
- Branch: `gate3-evaluation-alignment`

## 4. Evaluation Configuration

| Parameter | Value |
|---|---:|
| Validation chunks | 2,481 |
| Core categories | 10 |
| Total evaluation pairs | 24,810 |
| Unmasked evaluation pairs | 24,646 |
| Masked evaluation pairs | 164 |
| Chunk size | 768 |
| Chunk overlap | 512 |
| Chunk step | 256 |

## 5. September Baseline Verification

### Keyword Baseline

**Result: PASS — recorded in the source alignment report.**

All 24,810 validation scores were reproduced exactly.

### TF-IDF Baseline

**Result: PASS — recorded in the source alignment report.**

All 24,646 unmasked validation margins were reproduced within the required numerical tolerance, with identical detection decisions.

### Evaluation Alignment

**Result: PASS — recorded in the source alignment report.**

Both September baselines used identical chunk-category evaluation keys, targets, masks, document titles, and context-group identifiers.

## 6. October Transformer Alignment

The following checks passed during an earlier October notebook session:

- Full coverage of 2,481 validation chunks across 10 categories.
- Exact evaluation-key alignment with approved validation labels.
- Matching ground-truth targets and masks.
- Matching source metadata and validation text.
- Consistent category names despite differences in category ordering.

The complete transformer validation prediction CSV was not preserved. These historical results have not been independently reproduced for this artifact bundle.

## 7. Supporting Evidence

| Repository Path | Purpose |
|---|---|
| `notebooks/gate3_alignment_check.ipynb` | Alignment verification implementation |
| `reports/gate3_alignment/evaluation_alignment_report.md` | Original alignment findings |
| `reports/gate3_alignment/artifact_manifest.json` | Existing evidence inventory |
| `reports/gate3_evaluation/validation_rows.csv` | September validation evaluation rows |
| `data/gate3/validation_chunks_768_512.csv` | Frozen validation chunks |
| `data/gate3/validation_chunk_labels_768_512.csv` | Validation targets and masks |
| `data/splits/split_manifest.csv` | Source split and context-group metadata |
| `configs/Accenture_October_Transformer/selected_transformer_candidate_a/` | Available frozen transformer configuration and tokenizer files |

## 8. Reproducibility Limitations

The original October Candidate A transformer was trained by another team member.

The fine-tuned `model.safetensors` checkpoint is unavailable in the inspected local configuration directory.

A checkpoint located in the local Hugging Face cache did not match the expected Candidate A SHA-256 hash and cannot be treated as the original frozen model.

The complete transformer validation prediction CSV is also unavailable.

Consequently, independent reproduction of the October transformer predictions remains blocked.

## 9. Verification and Artifact Integrity

The artifact bundle must preserve committed source snapshots, identify the source revision, and record file sizes and SHA-256 hashes.

Artifact integrity verification is separate from model execution and evaluation reproducibility.

Recorded historical verification results must not be represented as newly executed checks.

## 10. Outstanding Requirements

- [ ] Obtain the original Candidate A checkpoint or complete validation prediction CSV.
- [ ] Verify the provenance and integrity of the recovered files.
- [ ] Independently reproduce transformer predictions if the original checkpoint becomes available.
- [ ] Recheck transformer evaluation alignment using the recovered evidence.
- [ ] Update the alignment artifact manifest.
- [ ] Complete artifact integrity verification.
- [ ] Obtain final approval.

## 11. Conclusion

The recorded results support evaluation alignment between the September baselines and the October transformer.

The September baselines have passed the documented verification checks. Full independent transformer reproducibility remains pending.

This artifact documents completed alignment work and outstanding limitations. It does not constitute final milestone approval or authorization to evaluate official-test data.

| [Gate 3.1 Alignment Verification](./gate3-alignment/README.md) | Evaluation alignment between September baselines and October ModernBERT, including verification results and outstanding reproducibility requirements. |