import json
import subprocess
import sys

from create_artifacts import (
    ROOT,
    ARTIFACTS,
    SOURCE_COMMIT,
    BUNDLES,
    resolve_files,
    sha256,
)


# STEP 1: Git helper

def git(*args):
    return subprocess.check_output(
        ["git", *args],
        cwd=ROOT,
    )


# STEP 2: Read JSON records

def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8")
    )


# STEP 3: Verify an individual artifact

def verify_artifact(name, tracked_files):
    folder = ARTIFACTS / name

    errors = []
    warnings = []

    print(f"\nVerifying artifact: {name}")

    # Check required files.

    required = [
        "README.md",
        "manifest.json",
        "verification.json",
    ]

    for filename in required:
        path = folder / filename

        if not path.is_file():
            errors.append(f"Missing: {filename}")

        elif path.stat().st_size == 0:
            errors.append(f"Empty: {filename}")

    if errors:
        return errors, warnings

    manifest = read_json(
        folder / "manifest.json"
    )

    verification = read_json(
        folder / "verification.json"
    )

    # STEP 4: Verify artifact identity and commit.

    for record in [manifest, verification]:

        if record.get("artifact") != name:
            errors.append("Artifact name mismatch")

        if record.get("source_commit") != SOURCE_COMMIT:
            errors.append("Source commit mismatch")

    entries = manifest["files"]

    if manifest["file_count"] != len(entries):
        errors.append("Manifest file count mismatch")

    # STEP 5: Verify manifest completeness.

    listed_paths = {
        entry["path"] for entry in entries
    }

    if len(listed_paths) != len(entries):
        errors.append("Duplicate manifest entries")

    actual_paths = {
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if path.is_file()
        and path != folder / "manifest.json"
    }

    for path in sorted(listed_paths - actual_paths):
        errors.append(f"Missing listed file: {path}")

    for path in sorted(actual_paths - listed_paths):
        errors.append(f"Unlisted file: {path}")

    # STEP 6: Verify sizes and SHA-256 hashes.

    for entry in entries:

        path = folder / entry["path"]

        if not path.resolve().is_relative_to(
            folder.resolve()
        ):
            errors.append(
                f"Invalid manifest path: {entry['path']}"
            )
            continue

        if not path.is_file():
            continue

        if path.stat().st_size != entry["size_bytes"]:
            errors.append(
                f"Size mismatch: {entry['path']}"
            )

        if sha256(path) != entry["sha256"]:
            errors.append(
                f"SHA-256 mismatch: {entry['path']}"
            )

    # STEP 7: Verify expected source inventory.

    expected_sources = set(
        resolve_files(
            [*BUNDLES[name], "requirements.txt"],
            tracked_files,
        )
    )

    snapshot_folder = folder / "files"

    actual_sources = {
        path.relative_to(snapshot_folder).as_posix()
        for path in snapshot_folder.rglob("*")
        if path.is_file()
    }

    for path in sorted(
        expected_sources - actual_sources
    ):
        errors.append(
            f"Missing source snapshot: {path}"
        )

    for path in sorted(
        actual_sources - expected_sources
    ):
        errors.append(
            f"Unexpected source snapshot: {path}"
        )

    # STEP 8: Compare snapshots against Git.

    for relative_path in sorted(
        expected_sources & actual_sources
    ):

        snapshot = snapshot_folder / relative_path

        original = git(
            "cat-file",
            "blob",
            f"{SOURCE_COMMIT}:{relative_path}",
        )

        if snapshot.read_bytes() != original:
            errors.append(
                f"Git source mismatch: {relative_path}"
            )

    # STEP 9: Verify Git history bundle if present.

    bundle = folder / "source.git.bundle"

    if bundle.is_file():

        result = subprocess.run(
            [
                "git",
                "bundle",
                "verify",
                str(bundle),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            errors.append(
                "Git bundle verification failed"
            )

        else:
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
                errors.append(
                    "Git bundle source commit mismatch"
                )

    else:
        warnings.append(
            "Git history bundle pending"
        )

    # STEP 10: Record reproducibility limitations.

    warnings.append(
        "Notebook execution not independently repeated"
    )

    if name in [
        "october-transformer",
        "gate3-alignment",
    ]:
        warnings.append(
            "Original transformer weights and full "
            "validation predictions unavailable"
        )

    if name == "gate3-review-bundles":
        warnings.append(
            "Review export completeness not established"
        )

    # STEP 11: Display verification results.

    print(f"  Source snapshots: {len(actual_sources)}")
    print(f"  Manifest entries: {len(entries)}")

    if errors:
        print("  Integrity status: FAIL")

        for error in errors:
            print(f"  ERROR: {error}")

    else:
        print("  Integrity status: PASS")

    for warning in warnings:
        print(f"  PENDING: {warning}")

    return errors, warnings


# STEP 12: Main verification workflow

def main():

    tracked_files = git(
        "ls-tree",
        "-r",
        "--name-only",
        SOURCE_COMMIT,
    ).decode("utf-8").splitlines()

    passed = 0
    failed = 0

    for name in BUNDLES:

        try:
            errors, warnings = verify_artifact(
                name,
                tracked_files,
            )

            if errors:
                failed += 1
            else:
                passed += 1

        except Exception as error:
            failed += 1
            print(f"  ERROR: {error}")

    print("\n" + "=" * 50)
    print("ARTIFACT VERIFICATION SUMMARY")
    print("=" * 50)

    print(f"Total artifacts: {len(BUNDLES)}")
    print(f"Integrity passed: {passed}")
    print(f"Integrity failed: {failed}")

    if failed:
        print("\nArtifact integrity verification failed.")
        sys.exit(1)

    print("\nAll artifact integrity checks passed.")
    print("Full reproducibility and milestone approval")
    print("remain separate requirements.")


if __name__ == "__main__":
    main()