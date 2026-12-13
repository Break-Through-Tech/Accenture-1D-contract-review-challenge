# Classifier samples

Excerpts for trying out `python -m src.transformer_pipeline.classify --text-file <file> --out <csv>`.
All three are verbatim slices of one **validation-split** contract (`data/splits/validation.json`), so the
model never trained on them. Each is under 768 words, so it becomes a single chunk. No core-category span is
cut off at an excerpt edge.

Contract: `WHITESMOKE,INC_11_08_2011-EX-10.26-PROMOTION AND DISTRIBUTION AGREEMENT`

| File | Excerpt chars | Annotated span inside | Expected core categories |
|---|---|---|---|
| `one.txt` | 19609–20957 | Expiration Date (20209–20351, clause 5.1 Term) | Expiration Date |
| `multi.txt` | 38779–40125 | Anti-Assignment + Change Of Control (clause 11.3 Assignment) | Anti-Assignment, Change Of Control |
| `none.txt` | 40715–42245 | Governing Law (41315–41644, clause 11.10), not one of the 10 core categories | none |

"Expected" means what the CUAD annotations say. The model can still disagree (e.g. a weak score on a
related category), and CUAD annotators sometimes miss clauses.

## Full contract

`full_contract.txt` is the complete text of the validation contract
`BLACKBOXSTOCKSINC_08_05_2014-EX-10.1-DISTRIBUTOR AGREEMENT` (2,706 words, 9 overlapping chunks).
It is the shortest validation contract with 5+ core categories annotated. CUAD annotates 7 of the 10:
Anti-Assignment, Cap On Liability, Change Of Control, Exclusivity, Expiration Date, Non-Compete, Renewal Term.
Not annotated: License Grant, Non-Transferable License, Uncapped Liability.
