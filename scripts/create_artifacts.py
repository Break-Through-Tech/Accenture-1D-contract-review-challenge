import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone


# STEP 1: Repository configuration

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"

SOURCE_COMMIT = "799cf116cba44c6c87444d3b70f9191720d6fdc5"


# STEP 2: Define artifact inventories

CHUNKS = [
    "data/gate3/train_chunks_768_512.csv",
    "data/gate3/train_chunk_labels_768_512.csv",
    "data/gate3/validation_chunks_768_512.csv",
    "data/gate3/validation_chunk_labels_768_512.csv",
]

VALIDATION = CHUNKS[2:]

SPLITS = [
    "data/splits/split_manifest.csv",
    "data/splits/split_verification.json",
]

KEYWORD = [
    "src/keyword_baseline/",
    "configs/keyword_rules_v1.json",
    "configs/keyword_thresholds_v1.json",
    "configs/keyword_freeze_v1.md",
    "reports/keyword_baseline/",
]

TFIDF = [
    "reports/tf_idf_baseline/",
    "notebooks/text_normalization.py",
]

TRANSFORMER = [
    "configs/Accenture_October_Transformer/"
    "selected_transformer_candidate_a/",
]

EVALUATION = [
    "notebooks/evaluation.py",
    "reports/gate3_evaluation/",
]

BUNDLES = {
    "gate3-chunking": [
        "notebooks/gate3_chunking.ipynb",
        "data/splits/train.json",
        "data/splits/validation.json",
        *SPLITS,
        *CHUNKS,
    ],

    "gate3-keyword-baseline": [
        "notebooks/keyword_baseline.ipynb",
        *KEYWORD,
        *CHUNKS,
        *SPLITS,
    ],

    "gate3-tfidf-baseline": [
        "notebooks/tf_idf_baseline.ipynb",
        *TFIDF,
        *CHUNKS,
        *SPLITS,
    ],

    "gate3-evaluation": [
        "notebooks/gate3_evaluation.ipynb",
        *EVALUATION,
        *KEYWORD,
        *TFIDF,
        *VALIDATION,
        *SPLITS,
    ],

    "gate3-independent-metric-check": [
        "notebooks/gate3_independent_metric_check.ipynb",
        "reports/gate3_evaluation/validation_rows.csv",
        "reports/gate3_evaluation/validation_summary.csv",
        "reports/gate3_evaluation/"
        "validation_category_results.csv",
    ],

    "gate3-review-bundles": [
        "notebooks/review_bundles.ipynb",
        "data/cuad/gate2_excerpt_review.csv",
        "data/splits/train.json",
        *SPLITS,
    ],

    "october-transformer": [
        "notebooks/october_transformer_colab.ipynb",
        *TRANSFORMER,
        *CHUNKS,
        *SPLITS,
    ],

    "gate3-alignment": [
        "notebooks/gate3_alignment_check.ipynb",
        "reports/gate3_alignment/",
        *EVALUATION,
        *KEYWORD,
        *TFIDF,
        *TRANSFORMER,
        *VALIDATION,
        *SPLITS,
    ],
}


# STEP 3: Git helper

def git(*args):
    return subprocess.check_output(
        ["git", *args],
        cwd=ROOT,
    )


# STEP 4: SHA-256 helper

def sha256(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for block in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            digest.update(block)

    return digest.hexdigest()


# STEP 5: JSON helper

def write_json(path, data):
    path.write_text(
        json.dumps(data, indent=2) + "\n",
        encoding="utf-8",
    )


# STEP 6: Resolve committed source files

def resolve_files(patterns, tracked_files):
    selected = set()

    for pattern in patterns:
        matches = [
            path for path in tracked_files
            if path == pattern
            or (
                pattern.endswith("/")
                and path.startswith(pattern)
            )
        ]

        if not matches:
            raise FileNotFoundError(
                f"Missing committed source: {pattern}"
            )

        selected.update(matches)

    return sorted(selected)


# STEP 7: Copy exact committed source files

def copy_source_files(folder, paths):
    for relative_path in paths:
        content = git(
            "cat-file",
            "blob",
            f"{SOURCE_COMMIT}:{relative_path}",
        )

        destination = folder / "files" / relative_path

        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination.write_bytes(content)

        if destination.read_bytes() != content:
            raise RuntimeError(
                f"Source mismatch: {relative_path}"
            )


# STEP 8: Record known limitations

def get_limitations(name):
    limitations = [
        "Notebook execution was not repeated.",
        "Model reproducibility was not independently "
        "established by this packaging script.",
    ]

    if name in [
        "october-transformer",
        "gate3-alignment",
    ]:
        limitations.extend([
            "Original fine-tuned model.safetensors "
            "weights are unavailable.",
            "Complete transformer validation predictions "
            "are unavailable.",
            "Independent transformer reproduction "
            "remains pending.",
        ])

    if name == "gate3-review-bundles":
        limitations.append(
            "Review export completeness has not "
            "been independently verified."
        )

    return limitations

def verify_git_bundle(folder):
    bundle = folder / "source.git.bundle"

    if not bundle.is_file():
        raise FileNotFoundError(
            f"Missing Git bundle: {bundle}"
        )

    git("bundle", "verify", str(bundle))

    heads = git(
        "bundle",
        "list-heads",
        str(bundle),
    ).decode().splitlines()

    commits = {
        line.split()[0]
        for line in heads
        if line.strip()
    }

    if SOURCE_COMMIT not in commits:
        raise RuntimeError(
            f"Git bundle commit mismatch: {bundle}"
        )

    return "PASS"

# STEP 9: Generate verification record

def create_verification(folder, name, paths):
    verification = {
        "artifact": name,
        "source_commit": SOURCE_COMMIT,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "packaging_environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "git": git("--version").decode().strip(),
        },

        "checks": {
            "source_commit_exists": "PASS",
            "committed_source_files_found": "PASS",
            "source_snapshot_byte_comparison": "PASS",
            "source_file_count": len(paths),
            "notebook_execution": "NOT_RUN",
            "git_bundle_verification": verify_git_bundle(folder),
            "official_test_evaluation": "NOT_RUN",
        },

        "limitations": get_limitations(name),
        "status": "PARTIAL",
    }

    write_json(
        folder / "verification.json",
        verification,
    )


# STEP 10: Generate artifact manifest

def create_manifest(folder, name):
    inventory = []

    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue

        if path == folder / "manifest.json":
            continue

        inventory.append({
            "path": path.relative_to(folder).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path),
        })

    manifest = {
        "schema_version": 1,
        "artifact": name,
        "source_commit": SOURCE_COMMIT,
        "file_count": len(inventory),
        "files": inventory,
    }

    write_json(
        folder / "manifest.json",
        manifest,
    )


# STEP 11: Main artifact generation workflow

def main():
    git(
        "cat-file",
        "-e",
        f"{SOURCE_COMMIT}^{{commit}}",
    )

    tracked_files = git(
        "ls-tree",
        "-r",
        "--name-only",
        SOURCE_COMMIT,
    ).decode("utf-8").splitlines()

    inventories = {}

    # Validate all inventories before copying files.

    for name, patterns in BUNDLES.items():
        folder = ARTIFACTS / name
        readme = folder / "README.md"

        if not readme.exists() or not readme.stat().st_size:
            raise RuntimeError(
                f"Missing or empty README: {readme}"
            )

        inventories[name] = resolve_files(
            [*patterns, "requirements.txt"],
            tracked_files,
        )

        snapshot_folder = folder / "files"

        if snapshot_folder.exists():
            unexpected = [
                path for path in snapshot_folder.rglob("*")
                if path.is_file()
                and path.relative_to(
                    snapshot_folder
                ).as_posix() not in inventories[name]
            ]

            if unexpected:
                raise RuntimeError(
                    f"Unexpected existing snapshots: {unexpected}"
                )

    # Generate all eight artifact inventories.

    for name, paths in inventories.items():
        folder = ARTIFACTS / name

        print(f"\nCreating artifact: {name}")

        copy_source_files(folder, paths)

        create_verification(folder, name, paths)

        create_manifest(folder, name)

        print(f"Source files copied: {len(paths)}")
        print("Manifest generated.")
        print("Verification record generated.")

    print("\nAll eight artifact inventories generated.")
    print("Git history bundles verified.")
    print("Final independent integrity checks remain pending.")


if __name__ == "__main__":
    main()