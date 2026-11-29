"""Run installed external scanners on exactly the frozen development file list."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from .benchmark import dataset_path, digest, evaluate_development, line_labels, read_metadata, score


def normalize_path(path, stage, allowed):
    value = str(path).replace("\\", "/")
    if Path(value).is_absolute():
        try:
            value = Path(value).resolve().relative_to(stage.resolve()).as_posix()
        except ValueError:
            raise ValueError("Tool output path outside staged input") from None
    while value.startswith("./"):
        value = value[2:]
    if value not in allowed:
        raise ValueError("Tool reported a path outside the manifest")
    return value


def normalize_report(tool, report, stage, line_counts):
    findings = []
    if tool == "gitleaks":
        if not isinstance(report, list):
            raise ValueError("Expected Gitleaks JSON list")
        candidates = ((r["File"], r["StartLine"], r.get("EndLine", r["StartLine"]), r["RuleID"]) for r in report)
    elif tool == "detect-secrets":
        candidates = ((path, r["line_number"], r["line_number"], r["type"]) for path, rows in report["results"].items() for r in rows)
    else:
        raise ValueError("Unknown tool")
    for path, first, last, rule in candidates:
        path = normalize_path(path, stage, line_counts)
        first, last = int(first), int(last)
        if not 1 <= first <= last <= line_counts[path]:
            raise ValueError("Tool output line range outside source file")
        findings.append({"path": path, "line": first, "end_line": last, "rule": rule, "masked_value": "[REDACTED]"})
    return findings


def execute(command, cwd, env):
    completed = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    if completed.returncode != 0:
        # Never echo arbitrary scanner stderr or source excerpts.
        raise RuntimeError(f"External scanner exited with code {completed.returncode}")
    return completed


def compare(root, manifest_path, gitleaks, split="development"):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    baseline = evaluate_development(root, manifest, split)
    entries = read_metadata(root, {repo["id"] for repo in manifest["repositories"] if repo["split"] == split})
    rows = [row for repo in manifest["repositories"] if repo["split"] == split for row in entries[repo["id"]]]
    labels = line_labels(rows)
    files = [f for repo in manifest["repositories"] if repo["split"] == split for f in repo["files"] if not f.get("excluded_cross_split_duplicate")]
    allowed_paths = {f["path"] for f in files}
    labels = {key: value for key, value in labels.items() if key[0] in allowed_paths}
    output = {
        "status": "incomplete", "split": split, "evaluation_split_scanned": split == "evaluation",
        "manifest_sha256": digest(manifest_path), "creddata_commit": manifest["creddata_commit"],
        "secretguard": baseline,
        "input_files": len(files), "input_bytes": sum(f["bytes"] for f in files),
        "external_tools": {},
        "notes": [
            "Metrics concern annotated T/F lines only; unlabeled and X findings are separate.",
            "Multiline ranges are expanded as reported by each tool. A header-only private-key report does not cover body lines.",
            "Files are presented equally; tool-specific internal filters may still skip content. Successful exit is not proof every byte was inspected.",
        ],
    }
    commands = {"gitleaks": shutil.which(gitleaks), "detect-secrets": shutil.which("detect-secrets")}
    tools = Path(".tools")
    tools.mkdir(exist_ok=True)
    env = os.environ.copy()
    for key in ("GITLEAKS_CONFIG", "GITLEAKS_CONFIG_TOML"):
        env.pop(key, None)
    with tempfile.TemporaryDirectory(prefix="comparison-", dir=tools.resolve()) as temporary:
        temporary = Path(temporary)
        stage = temporary / "input"
        stage.mkdir()
        line_counts = {}
        for record in files:
            source = dataset_path(root, record["path"])
            if digest(source) != record["sha256"]:
                raise ValueError("Input changed after baseline measurement")
            target = dataset_path(stage, record["path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            line_counts[record["path"]] = len(source.read_text(encoding="utf-8-sig").splitlines())
        for tool, executable in commands.items():
            if executable is None:
                output["external_tools"][tool] = {"status": "not_installed"}
                continue
            executable = str(Path(executable).resolve())
            version_command = [executable, "version" if tool == "gitleaks" else "--version"]
            try:
                version = execute(version_command, stage, env).stdout.strip()
                if tool == "gitleaks":
                    raw_path = temporary / "gitleaks.json"
                    arguments = ["dir", ".", "--exit-code", "0", "--redact=100", "--report-format", "json", "--report-path", str(raw_path), "--no-banner", "--no-color"]
                else:
                    arguments = ["scan", ".", "--all-files", "--no-verify"]
                started = time.perf_counter()
                completed = execute([executable, *arguments], stage, env)
                elapsed = time.perf_counter() - started
                raw_report = json.loads(raw_path.read_text(encoding="utf-8") if tool == "gitleaks" else completed.stdout)
                findings = normalize_report(tool, raw_report, stage, line_counts)
                predictions = {(f["path"], line) for f in findings for line in range(f["line"], f["end_line"] + 1)}
                output["external_tools"][tool] = {
                    "status": "complete", "version": version, "executable_sha256": digest(Path(executable)),
                    "arguments": ["<temporary-report>" if tool == "gitleaks" and arg == str(raw_path) else arg for arg in arguments],
                    "seconds": round(elapsed, 4), "metrics": score(labels, predictions),
                    "findings_count": len(findings), "predicted_lines": len(predictions), "findings": findings,
                    "configuration": {k: raw_report[k] for k in ("plugins_used", "filters_used") if tool == "detect-secrets" and k in raw_report},
                }
            except (ValueError, KeyError, TypeError, OSError, RuntimeError, subprocess.TimeoutExpired) as error:
                output["external_tools"][tool] = {"status": "failed", "error_type": type(error).__name__}
    if all(record["status"] == "complete" for record in output["external_tools"].values()):
        output["status"] = "complete"
    output["secretguard"]["detector_sha256"] = digest(Path(__file__).with_name("scanner.py"))
    output["runner_sha256"] = digest(Path(__file__))
    output["scoring_sha256"] = digest(Path(__file__).with_name("benchmark.py"))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/external/CredData"))
    parser.add_argument("--manifest", type=Path, default=Path("experiments/creddata_manifest.json"))
    parser.add_argument("--gitleaks", default="gitleaks")
    parser.add_argument("--output", type=Path, default=Path("results/tool_comparison.json"))
    args = parser.parse_args()
    output = compare(args.root, args.manifest, args.gitleaks)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Comparison {output['status']}: {args.output}")
    for tool, record in output["external_tools"].items():
        print(f"{tool}: {record['status']}")
    if output["status"] != "complete":
        sys.exit(1)


if __name__ == "__main__":
    main()
