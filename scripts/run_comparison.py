"""Windows bootstrap: isolated pinned tools, checksum validation, development-only run."""

import hashlib
import io
import json
import os
from pathlib import Path
import platform
import runpy
import subprocess
import sys
import urllib.request
import venv
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
GITLEAKS_VERSION = "8.30.1"
DETECT_SECRETS_VERSION = "1.5.0"


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "SecretGuard-BIL420"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def main():
    if platform.system() != "Windows" or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise RuntimeError("Run this bootstrap in Windows PowerShell using 64-bit Python")
    os.chdir(PROJECT)
    environment = PROJECT / ".venv"
    python = environment / "Scripts" / "python.exe"
    if not python.exists():
        venv.EnvBuilder(with_pip=True).create(environment)
    print("Installing detect-secrets in project virtual environment...", flush=True)
    subprocess.run([str(python), "-m", "pip", "install", f"detect-secrets=={DETECT_SECRETS_VERSION}"], check=True)
    tools = PROJECT / ".tools"
    tools.mkdir(exist_ok=True)
    executable = tools / "gitleaks.exe"
    provenance = tools / "gitleaks_install.json"
    installed = json.loads(provenance.read_text()) if provenance.exists() else {}
    if not executable.exists() or installed.get("version") != GITLEAKS_VERSION or installed.get("exe_sha256") != hashlib.sha256(executable.read_bytes()).hexdigest():
        base = f"https://github.com/gitleaks/gitleaks/releases/download/v{GITLEAKS_VERSION}/"
        filename = f"gitleaks_{GITLEAKS_VERSION}_windows_x64.zip"
        print(f"Downloading official Gitleaks {GITLEAKS_VERSION} archive...", flush=True)
        checksums = download(base + f"gitleaks_{GITLEAKS_VERSION}_checksums.txt").decode()
        checksum = next(line.split()[0] for line in checksums.splitlines() if line.split()[-1].lstrip("*") == filename)
        archive_bytes = download(base + filename)
        if hashlib.sha256(archive_bytes).hexdigest() != checksum:
            raise RuntimeError("Gitleaks archive checksum mismatch")
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
            # Only extract the executable; no archive path extraction.
            binary = archive.read("gitleaks.exe")
        executable.write_bytes(binary)
        provenance.write_text(json.dumps({"version": GITLEAKS_VERSION, "url": base + filename, "archive_sha256": checksum, "exe_sha256": hashlib.sha256(binary).hexdigest()}, indent=2))
    freeze = subprocess.run([str(python), "-m", "pip", "freeze"], check=True, capture_output=True, text=True).stdout
    (tools / "benchmark_environment.txt").write_text(freeze, encoding="utf-8")
    env = os.environ.copy()
    env["PATH"] = str(environment / "Scripts") + os.pathsep + env.get("PATH", "")
    print("Running comparison on development files only...", flush=True)
    __version__ = runpy.run_path(str(PROJECT/'secretguard/__init__.py'))['__version__']
    output = PROJECT / 'results' / f'tool_comparison_v{__version__.replace(".", "_")}.json'
    if output.exists():
        raise ValueError('This version already has a development comparison; preserve it instead of overwriting')
    subprocess.run([str(python), "-m", "secretguard.compare", "--gitleaks", str(executable), '--output', str(output)], env=env, check=True)


if __name__ == "__main__":
    main()
