"""Reproducible CredData subset and annotated-line development measurements."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import time

from . import __version__
from .scanner import MAX_BYTES, MODES, finding_lines, scan_text


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def dataset_path(root, relative):
    posix = PurePosixPath(relative)
    if posix.is_absolute() or ".." in posix.parts or "\\" in relative:
        raise ValueError("Invalid metadata path")
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Metadata path escapes dataset")
    return path


def read_metadata(root, only_repositories=None):
    entries = {}
    validated = set()
    for file in sorted((root / "meta").glob("*.csv")):
        if only_repositories is not None and file.stem not in only_repositories:
            continue
        with file.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            if row["FilePath"] not in validated:
                dataset_path(root, row["FilePath"])
                validated.add(row["FilePath"])
            if row["GroundTruth"] not in {"T", "F", "X"}:
                raise ValueError("Unknown label")
            if not 1 <= int(row["LineStart"]) <= int(row["LineEnd"]):
                raise ValueError("Invalid annotation range")
        entries[file.stem] = rows
    if not entries:
        raise ValueError("No metadata found")
    return entries


def line_labels(rows):
    labels = defaultdict(set)
    for row in rows:
        for line in range(int(row["LineStart"]), int(row["LineEnd"]) + 1):
            labels[(row["FilePath"], line)].add(row["GroundTruth"])
    return dict(labels)


def score(labels, predictions):
    counts = Counter()
    for key, values in labels.items():
        detected = key in predictions
        if values == {"T"}:
            counts["tp" if detected else "fn"] += 1
        elif values == {"F"}:
            counts["fp" if detected else "tn"] += 1
        else:
            category = "x" if values == {"X"} else "conflicting"
            counts[f"{category}_lines"] += 1
            counts[f"{category}_predicted_lines"] += int(detected)
    counts["unlabeled_predicted_lines"] = len(predictions - labels.keys())
    tp, fp, fn = (counts[k] for k in ("tp", "fp", "fn"))
    return {
        **{k: counts[k] for k in ("tp", "fp", "tn", "fn", "x_lines", "x_predicted_lines", "conflicting_lines", "conflicting_predicted_lines", "unlabeled_predicted_lines")},
        "precision_labeled": tp / (tp + fp) if tp + fp else None,
        "recall_labeled": tp / (tp + fn) if tp + fn else None,
        "f1_labeled": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
    }


def prepare(root):
    entries = read_metadata(root)
    revision = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    referenced = sorted({r["FilePath"] for rows in entries.values() for r in rows})
    missing = [path for path in referenced if not dataset_path(root, path).is_file()]
    repos = sorted(entries, key=lambda repo: hashlib.sha256(repo.encode()).hexdigest())[:20]
    if len(repos) < 20:
        raise ValueError("At least 20 repositories required by protocol")
    manifest = {
        "schema": 1, "creddata_commit": revision,
        "selection": "first 20 repository IDs in SHA-256 order; first 10 development, next 10 evaluation",
        "audit": {"metadata_rows": sum(map(len, entries.values())), "referenced_files": len(referenced), "missing_files": missing},
        "repositories": [],
    }
    development_hashes = set()
    for i, repo in enumerate(repos):
        files = []
        for relative in sorted({r["FilePath"] for r in entries[repo]}):
            file = dataset_path(root, relative)
            if not file.is_file():
                raise ValueError(f"Selected file missing: {relative}")
            file_hash = digest(file)
            overlap = i >= 10 and file_hash in development_hashes
            if i < 10:
                development_hashes.add(file_hash)
            files.append({"path": relative, "sha256": file_hash, "bytes": file.stat().st_size, "excluded_cross_split_duplicate": overlap})
        license_files = sorted(p for p in (root / "data" / repo).rglob("*") if p.is_file() and ("licen" in p.name.lower() or "copying" in p.name.lower()))
        manifest["repositories"].append({
            "id": repo, "split": "development" if i < 10 else "evaluation",
            "metadata_sha256": digest(root / "meta" / f"{repo}.csv"),
            "annotation_labels": dict(Counter(r["GroundTruth"] for r in entries[repo])),
            "licenses": [{"path": p.relative_to(root).as_posix(), "sha256": digest(p)} for p in license_files],
            "files": files,
        })
    return manifest


def evaluate_development(root, manifest, split="development", *, detector=None, version=None):
    if split not in {"development", "evaluation"}:
        raise ValueError("Unknown split")
    detector = detector or scan_text
    entries = read_metadata(root, {repo["id"] for repo in manifest["repositories"] if repo["split"] == split})
    rows, texts, skipped = [], {}, []
    for repo in manifest["repositories"]:
        if repo["split"] != split:
            continue
        if digest(root / "meta" / f"{repo['id']}.csv") != repo["metadata_sha256"]:
            raise ValueError("Metadata changed since manifest creation")
        rows.extend(entries[repo["id"]])
        excluded = {r["path"] for r in repo["files"] if r.get("excluded_cross_split_duplicate")}
        rows = [row for row in rows if row["FilePath"] not in excluded]
        for record in repo["files"]:
            if record.get("excluded_cross_split_duplicate"):
                continue
            file = dataset_path(root, record["path"])
            if digest(file) != record["sha256"]:
                raise ValueError("Dataset file changed since manifest creation")
            if record["bytes"] > MAX_BYTES:
                skipped.append({"path": record["path"], "reason": "too_large"})
                continue
            raw = file.read_bytes()
            try:
                if b"\0" in raw:
                    raise UnicodeError()
                texts[record["path"]] = raw.decode("utf-8-sig")
            except UnicodeError:
                skipped.append({"path": record["path"], "reason": "unsupported_encoding_or_binary"})
    labels = line_labels(rows)
    # Validate annotation line ranges for files we can decode; never silently score bad ranges.
    line_counts = {path: len(text.splitlines()) for path, text in texts.items()}
    invalid = [key for key in labels if key[0] in line_counts and key[1] > line_counts[key[0]]]
    if invalid:
        raise ValueError(f"Annotations exceed file length: {len(invalid)}")
    result = {
        "status": "development_baseline_only" if split == "development" else "heldout_evaluation", "secretguard_version": version or __version__,
        "creddata_commit": manifest["creddata_commit"], "scoring_unit": "unique annotated file/line",
        "scanned_files": len(texts), "skipped_files": skipped,
        "unscanned_annotated_lines": sum(key[0] not in texts for key in labels),
        "coverage_policy": "Skipped files remain in denominators; missing T predictions count as FN",
        "evaluation_split_scanned": split == "evaluation",
        "settings": {"entropy_threshold": 4.0, "entropy_min_length": 20, "entropy_max_length": 256, "max_file_bytes": MAX_BYTES,
                     "generic_key_min_length": 16, "generic_key_min_entropy": 3.5,
                     "filtered_entropy_requires_secret_context": True},
        "modes": {},
    }
    for mode in MODES:
        started = time.perf_counter()
        predictions, count = set(), 0
        for path, text in texts.items():
            findings = detector(text, path, mode)
            predictions.update((f.path, line) for f in findings for line in finding_lines(f))
            count += len(findings)
        result["modes"][mode] = {**score(labels, predictions), "findings": count, "predicted_lines": len(predictions), "seconds": round(time.perf_counter() - started, 4)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "development"))
    parser.add_argument("--root", type=Path, default=Path("data/external/CredData"))
    parser.add_argument("--manifest", type=Path, default=Path("experiments/creddata_manifest.json"))
    parser.add_argument("--output", type=Path, default=Path("results/development_v0_2.json"))
    args = parser.parse_args()
    if args.operation == "prepare":
        if args.manifest.exists():
            parser.error("Manifest already exists; choose a new path instead of overwriting the split")
        result = prepare(args.root)
        target = args.manifest
    else:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        result = evaluate_development(args.root, manifest)
        result["manifest_sha256"] = digest(args.manifest)
        # Record detector source so later implementation changes cannot be mistaken for this baseline.
        result["detector_sha256"] = digest(Path(__file__).with_name("scanner.py"))
        target = args.output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
