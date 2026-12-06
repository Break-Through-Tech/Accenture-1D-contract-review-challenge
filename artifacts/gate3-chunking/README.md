# Gate 3 Work Bundle: Contract Chunking and Label Generation

This report documents the chunking and label-generation analysis for the Accenture 1D Contract Review Challenge, using the CUAD dataset and the ten proposed Core Categories. The supporting analysis is recorded in [`notebooks/gate3_chunking.ipynb`](https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge/blob/main/notebooks/gate3_chunking.ipynb).

## Outcome

The notebook compares five fixed-window chunking configurations and recommends a 768-token window with 512-token overlap and a 256-token step. In the recorded training analysis, this configuration fully contains all 2,695 extracted Core Category annotation spans. The recorded validation check also reports zero lost positive spans.

The configuration generates 9,765 training chunks and 2,481 validation chunks, with one label row per chunk and Core Category. The notebook records successful structural checks and CSV exports. These findings establish annotation containment under the notebook's tokenization and offset definitions; they do not establish classifier performance or formal milestone acceptance.

## Work completed

- Loaded the existing contract-level training and validation JSON splits (326 and 82 contracts, respectively).
- Checked that each of the ten proposed Core Categories has positive and negative contracts in both splits.
- Implemented deterministic whitespace tokenization with original character offsets.
- Generated fixed-window chunks using five window/overlap configurations and retained chunk identifiers, configuration metadata, offsets and SHA-256 text hashes.
- Extracted Core Category answer spans and checked their character offsets against the original context.
- Assigned positive, negative and masked chunk–category labels using annotation containment and overlap.
- Compared annotation coverage and chunk volume on the training split, investigated uncovered spans and recommended a configuration.
- Applied the recommended configuration to both splits, checked structural integrity and exported four CSV tables.

## Data sources and provenance

| Input | Purpose |
| --- | --- |
| `data/splits/train.json` | Training-only candidate comparison and final training artifacts |
| `data/splits/validation.json` | Category eligibility and final validation artifacts |
| `notebooks/gate3_chunking.ipynb` | Executable analysis and recorded evidence |

The notebook metadata identifies Python 3.12.15. The analysis uses pandas and Python standard-library modules including `json`, `pathlib`, `re` and `hashlib`. Exact dependency versions, input hashes and a verified source commit are not established by this report. The inspected notebook's Git blob SHA is `1c17eee59d59855fec20b083ed1b8bc4746d7692`; this identifies the notebook file, not a repository commit.

### Core Category eligibility

The ten categories are Anti-Assignment, Change Of Control, Expiration Date, Renewal Term, License Grant, Non-Transferable License, Exclusivity, Non-Compete, Cap On Liability and Uncapped Liability. A contract is positive for a category if at least one corresponding QA item is not marked impossible. All ten categories pass the recorded requirement of at least one positive and one negative contract in each split.

## Methodology and technical decisions

### Tokenization and chunk generation

A token is a contiguous non-whitespace sequence. Character offsets are preserved so that chunks can be compared directly with CUAD answer annotations. Chunk generation uses source text without consulting annotation labels. Each window advances by `chunk_size - overlap`; the final window may be shorter. Chunk IDs incorporate the contract title, configuration and chunk index. The configuration version is `gate3_chunking_v1`.

### Label assignment

| Label | Target | Mask | Condition |
| --- | ---: | ---: | --- |
| Positive | 1 | 0 | At least one complete annotation of the category is contained in the chunk |
| Masked | 0 | 1 | Partial overlap exists, but no complete annotation of that category is contained |
| Negative | 0 | 0 | Neither complete containment nor partial overlap exists |

Complete containment takes precedence over partial overlap. Downstream training must honor the mask to avoid treating masked pairs as ordinary negatives.

### Coverage evaluation

A span is fully covered if at least one chunk contains its complete character interval. A lost positive is a span without such a chunk. The boundary-split flag records partial overlap with any chunk, even if another chunk fully contains the span. Consequently, boundary-split and fully-covered counts can overlap.

## Important findings

The training split contains 2,695 extracted Core Category spans across 296 contracts.

| Configuration (window/overlap) | Training chunks | Fully covered spans | Lost positives | Boundary splits | Masked pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 512/0 | 5,280 | 2,403 | 292 | 292 | 391 |
| 512/128 | 6,875 | 2,675 | 20 | 740 | 495 |
| 512/256 | 10,076 | 2,693 | 2 | 600 | Not reported |
| 512/384 | 19,650 | 2,694 | 1 | Not reported | Not reported |
| 768/512 | 9,765 | 2,695 | 0 | 596 | 699 |

Increasing overlap within 512-token windows reduced the number of uncovered annotations but did not eliminate them. The remaining 512/384 case was a 479-token Non-Compete annotation; its position relative to fixed window starts prevented full containment.

The 768/512 candidate achieved complete observed training span coverage while producing fewer chunks than either 512/256 or 512/384. Compared with 512/128, it produces 2,890 additional training chunks (approximately 42.0% more). Chunk counts measure data volume, not measured execution time or memory use.

### Recommended configuration and decision boundary

The notebook recommends 768/512 because it is the only tested configuration with zero lost training positives. However, earlier notebook documentation describes a fixed 512-token milestone requirement. The 768-token alternative therefore requires confirmation of project-owner acceptance. The notebook's printed approval label alone does not establish formal approval.

### Final recorded results

| Metric | Training | Validation |
| --- | ---: | ---: |
| Contracts in input split | 326 | 82 |
| Chunks | 9,765 | 2,481 |
| Chunk–category rows | 97,650 | 24,810 |
| Masked pairs | 699 | 164 |
| Lost positive spans | 0 | 0 |

## Files delivered

The notebook records the following export paths. Their current existence, byte sizes and hashes have not been independently verified.

| Repository-relative path | Why it is included |
| --- | --- |
| `notebooks/gate3_chunking.ipynb` | Analysis, implementation, comparison and recorded verification evidence |
| `data/gate3/train_chunks_768_512.csv` | Training chunk text, identifiers, offsets and configuration metadata |
| `data/gate3/validation_chunks_768_512.csv` | Validation chunk text and metadata |
| `data/gate3/train_chunk_labels_768_512.csv` | Training targets, masks and category labels |
| `data/gate3/validation_chunk_labels_768_512.csv` | Validation targets, masks and category labels |

## Verification

The following results are taken from the notebook's saved execution outputs, not a new independent run.

| Check | Recorded result |
| --- | --- |
| Input split files exist | Both true |
| Core Category eligibility assertion | All 10 categories pass |
| Extracted answer text matches source offsets | Assertion completed during span extraction |
| Expected label row counts | 97,650 training; 24,810 validation |
| Ten label rows per chunk | Passed in both splits |
| Final span containment | Zero lost positives in both splits |
| Binary target and mask values | Passed |
| Unique chunk IDs within each split | Passed |
| CSV export | Notebook reports successful export |

The notebook does not independently verify train/validation disjointness, exact category uniqueness per chunk, input file integrity or downstream mask handling. Those checks should not be represented as completed here.

### Reproduce the analysis

From the repository root, activate the project's Python environment with pandas and Jupyter installed. Ensure the saved split files are present, then launch Jupyter from the notebook directory:

```bash
cd notebooks
jupyter notebook gate3_chunking.ipynb
```

Restart the kernel and run all cells in order. The notebook resolves the project root as `Path.cwd().parent`, so confirm that its working directory is `notebooks/`. Review the candidate comparison, eligibility assertions, final coverage counts and integrity checks. Confirm that the four expected CSV files are generated under `data/gate3/`.

This is a proposed reproduction procedure, not a command sequence independently executed for this report. Record the actual environment, source commit, input hashes, commands and results when sealing the work bundle.

## Risks and limitations

- Whitespace-based token counts may differ from the downstream model tokenizer's counts and context limits.
- Chunk generation uses the first paragraph context of each contract, while span extraction iterates all paragraphs. The notebook does not explicitly verify that each contract has exactly one context or that offsets from additional contexts are aligned with the chunked text.
- The analysis relies on existing split files and does not recreate them or independently verify their disjointness.
- Complete observed span containment does not establish annotation completeness, classifier accuracy, precision, recall or F1.
- Increased chunk volume can raise storage and processing costs; runtime and memory were not benchmarked.
- Downstream code must respect the label mask. That behavior is not tested here.
- The recommended window differs from the stated 512-token milestone requirement; formal acceptance remains unverified.

## Artifact integrity and handoff status

This README is a report-style handoff based on the inspected notebook. It is not a sealed or independently verified artifact bundle. To match the example repository's complete Issue Work Bundle approach, associate the report with the actual Issue and pull request, capture the verified source commit and required file snapshots, generate `verification.json` and `manifest.json` from real execution evidence, and include `source.git.bundle` if required by the team's workflow. Do not mark the bundle as milestone-approved until the required acceptance and verification steps have succeeded.
