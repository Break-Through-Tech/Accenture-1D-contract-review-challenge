"""Classify contract chunks into the 10 core categories with the frozen ModernBERT Candidate A.

Run from the repo root, e.g.
  .venv/Scripts/python -m src.transformer_pipeline.classify --chunks data/gate3/validation_chunks_768_512.csv \
      --out reports/transformer/validation_scores.csv
  .venv/Scripts/python -m src.transformer_pipeline.classify --text-file my_contract.txt --out scores.csv
  .venv/Scripts/python -m src.transformer_pipeline.classify --self-check

Output is long format (one row per chunk x category), like the Gate 3 label files:
  chunk_id, char_start, char_end, category, score, threshold, margin, predicted
score = sigmoid output (uncalibrated); predicted = score >= the category's frozen validation threshold.
Also writes <out>_contract_summary.csv: one row per contract x category with the best chunk's score
(that chunk_id / char range is the evidence location), and prints each contract's predicted categories.
Never point this at the official test set: AUTH-TEST-001 covers only the two baselines.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "configs" / "Accenture_October_Transformer" / "selected_transformer_candidate_a"
CHUNK_SIZE, OVERLAP = 768, 512  # frozen gate3_chunking_v1
MAX_LENGTH = 4096


def sha256(data):
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def chunk_text(text, title="input"):
    '''Split text into 768/512 whitespace-token chunks with source offsets.

    Copy of chunk_text in gate3_chunking.ipynb (it lives in a notebook, so it can't be imported);
    --self-check asserts the two still produce identical chunks.
    '''
    tokens = list(re.finditer(r"\S+", text))
    rows = []
    for index, start in enumerate(range(0, len(tokens), CHUNK_SIZE - OVERLAP)):
        end = min(start + CHUNK_SIZE, len(tokens))
        char_start, char_end = tokens[start].start(), tokens[end - 1].end()
        chunk = text[char_start:char_end]
        rows.append({
            "chunk_id": f"{title}__768_512__chunk_{index:04d}",
            "char_start": char_start,
            "char_end": char_end,
            "text": chunk,
            "text_hash": sha256(chunk),
        })
        if end == len(tokens):
            break
    return pd.DataFrame(rows, columns=["chunk_id", "char_start", "char_end", "text", "text_hash"])


def load_chunks(path):
    '''Load a Gate 3 chunk CSV and verify every text_hash.'''
    chunks = pd.read_csv(path, usecols=["chunk_id", "char_start", "char_end", "text", "text_hash"],
                         keep_default_na=False)
    # Older checkouts may have CRLF-converted copies (see AGENTS.md Gotchas)
    chunks["text"] = chunks["text"].str.replace("\r\n", "\n")
    bad = chunks[chunks["text"].map(sha256) != chunks["text_hash"]]
    assert bad.empty, f"{len(bad)} chunks fail text_hash, e.g. {bad.chunk_id.iloc[0]}"
    return chunks


def load_tokenizer():
    '''Load tokenizer.json directly.

    The package was saved with transformers 5.x (tokenizer_class "TokenizersBackend"), which the pinned
    4.57.6 can't resolve via AutoTokenizer; the special tokens come from the frozen tokenizer_config.json.
    '''
    from transformers import PreTrainedTokenizerFast

    cfg = json.loads((MODEL_DIR / "tokenizer_config.json").read_text())
    special = {k: cfg[k] for k in ("cls_token", "sep_token", "pad_token", "mask_token", "unk_token")}
    return PreTrainedTokenizerFast(tokenizer_file=str(MODEL_DIR / "tokenizer.json"),
                                   model_max_length=cfg["model_max_length"], **special)


def load_package():
    '''Verify the frozen package against file_hashes.json, then load it.'''
    import torch
    from transformers import AutoModelForSequenceClassification

    weights = MODEL_DIR / "model.safetensors"
    if not weights.exists():
        raise SystemExit(f"Missing {weights.relative_to(ROOT)}: download it from the team Google Drive "
                         "(MyDrive/Accenture_October_Transformer/).")
    for name, digest in json.loads((MODEL_DIR / "file_hashes.json").read_text()).items():
        with open(MODEL_DIR / name, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise SystemExit(f"{name} does not match file_hashes.json; the frozen package is not intact.")

    categories = json.loads((MODEL_DIR / "category_order.json").read_text())
    thresholds = json.loads((MODEL_DIR / "thresholds.json").read_text())
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = load_tokenizer()
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR).to(device).eval()
    assert [model.config.id2label[i] for i in range(len(categories))] == categories
    return tokenizer, model, categories, thresholds, device


def classify(chunks, tokenizer, model, categories, thresholds, device):
    '''Score each chunk's raw text (no normalize_text: the model was trained on raw chunk text).'''
    import torch

    rows = []
    # shortcut: one chunk per forward pass (~1 s/chunk on CPU); batch with padding if runs get too slow
    for i, chunk in enumerate(chunks.itertuples(index=False), 1):
        enc = tokenizer(chunk.text, truncation=True, max_length=MAX_LENGTH, return_tensors="pt").to(device)
        with torch.inference_mode():
            scores = torch.sigmoid(model(**enc).logits)[0].tolist()
        for category, score in zip(categories, scores):
            threshold = thresholds[category]
            rows.append({
                "chunk_id": chunk.chunk_id,
                "char_start": chunk.char_start,
                "char_end": chunk.char_end,
                "category": category,
                "score": score,
                "threshold": threshold,
                "margin": score - threshold,
                "predicted": int(score >= threshold),
            })
        if i % 100 == 0:
            print(f"  scored {i}/{len(chunks)} chunks")
    return pd.DataFrame(rows)


def contract_summary(scores):
    '''Roll chunk scores up to one row per contract x category.

    Chunks overlap, so a clause appears in several of them; the contract's score for a category is its
    best chunk's score, and that chunk is kept as the evidence location.
    '''
    contract = scores["chunk_id"].str.rsplit("__768_512__", n=1).str[0]
    best = scores.groupby([contract, scores["category"]], sort=False)["score"].idxmax()
    summary = scores.loc[best.values].reset_index(drop=True)
    summary.insert(0, "contract", best.index.get_level_values(0))
    return summary


def self_check():
    '''Check the chunker reproduces the committed validation chunks (no weights needed).'''
    contracts = json.loads((ROOT / "data" / "splits" / "validation.json").read_text(encoding="utf-8"))["data"]
    committed = load_chunks(ROOT / "data" / "gate3" / "validation_chunks_768_512.csv")
    mine = pd.concat([chunk_text(c["paragraphs"][0]["context"], c["title"]) for c in contracts])
    pd.testing.assert_frame_equal(mine.reset_index(drop=True), committed.reset_index(drop=True))
    print(f"OK: chunker matches all {len(committed)} committed validation chunks.")

    if not (MODEL_DIR / "model.safetensors").exists():
        print("Skipped score check: model.safetensors not downloaded yet.")
        return
    # Scores must match the Colab run (transformers 5.x, GPU) up to float noise
    reference = pd.read_csv(ROOT / "data" / "artifacts" / "october_transformer" /
                            "candidate_a_validation_predictions.csv", usecols=["chunk_id", "category", "score"])
    mine = classify(committed.head(20), *load_package())
    joined = mine.merge(reference, on=["chunk_id", "category"], suffixes=("", "_ref"))
    assert len(joined) == len(mine)
    worst = (joined.score - joined.score_ref).abs().max()
    assert worst < 1e-3, f"scores differ from the committed Colab predictions by up to {worst:.2e}"
    print(f"OK: first 20 validation chunks match the committed Candidate A scores (max diff {worst:.1e}).")


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--chunks", help="Gate 3 chunk CSV (chunk_id, char_start, char_end, text, text_hash)")
    src.add_argument("--text-file", help="raw contract text; chunked here with the frozen 768/512 method")
    src.add_argument("--self-check", action="store_true", help="verify the chunker, then exit")
    ap.add_argument("--out", help="output CSV path")
    args = ap.parse_args()

    if args.self_check:
        return self_check()
    if not args.out:
        ap.error("--out is required")

    if args.chunks:
        chunks = load_chunks(args.chunks)
    else:
        path = Path(args.text_file)
        chunks = chunk_text(path.read_text(encoding="utf-8"), path.stem)
    print(f"{len(chunks)} chunks")

    scores = classify(chunks, *load_package())
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    scores.to_csv(out, index=False)
    print(f"wrote {out} ({scores.predicted.sum()} positive chunk predictions)")

    summary = contract_summary(scores)
    summary_out = out.with_name(f"{out.stem}_contract_summary.csv")
    summary.to_csv(summary_out, index=False)
    print(f"wrote {summary_out}")

    for contract, group in summary.groupby("contract", sort=False):
        print(f"\n{contract}")
        positives = group[group.predicted == 1].sort_values("score", ascending=False)
        if positives.empty:
            print("  No categories predicted.")
        for row in positives.itertuples():
            print(f"  {row.category}: {row.score:.3f} (threshold {row.threshold:.3f}, "
                  f"best chunk {row.chunk_id.rsplit('_', 1)[-1]}, chars {row.char_start}-{row.char_end})")


if __name__ == "__main__":
    main()
