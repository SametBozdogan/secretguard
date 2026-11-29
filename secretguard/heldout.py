"""Freeze existing detector and run the reserved CredData split once."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil

from .benchmark import digest
from .compare import compare


def main():
    project = Path.cwd()
    manifest = project/'experiments/creddata_manifest.json'
    output = project/'results/heldout_comparison.json'
    freeze_path = project/'experiments/heldout_freeze.json'
    if output.exists():
        raise ValueError('Heldout result already exists; preserve it instead of overwriting')
    gitleaks = project/'.tools/gitleaks.exe'
    detect = project/'.venv/Scripts/detect-secrets.exe'
    if not gitleaks.is_file() or not detect.is_file():
        raise ValueError('Install comparison tools before opening heldout split')
    hashes = {str(p.relative_to(project)): digest(p) for p in [
        project/'secretguard/scanner.py',project/'secretguard/benchmark.py',
        project/'secretguard/compare.py', project/'secretguard/supplement.py',
        manifest, gitleaks, detect]}
    frozen = {'frozen_before_evaluation': True, 'created_at': datetime.now(timezone.utc).isoformat(),
              'hashes': hashes, 'policy': 'Existing v0.2 rules and thresholds unchanged; reserved evaluation repositories only.'}
    if freeze_path.exists():
        if json.loads(freeze_path.read_text())['hashes'] != hashes:
            raise ValueError('Frozen files changed; do not retune against heldout data')
    else:
        freeze_path.write_text(json.dumps(frozen,indent=2)+'\n',encoding='utf-8')
    snapshot = project/'experiments/frozen_v0_2_scanner.py'
    if not snapshot.exists():
        shutil.copyfile(project/'secretguard/scanner.py', snapshot)
    os.environ['PATH'] = str(detect.parent)+os.pathsep+os.environ.get('PATH','')
    result = compare(project/'data/external/CredData', manifest, str(gitleaks), split='evaluation')
    result['freeze_sha256'] = digest(freeze_path)
    result['completed_at'] = datetime.now(timezone.utc).isoformat()
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Heldout comparison:',result['status'],'files:',result['input_files'])
    for tool, record in result['external_tools'].items():print(tool,record['status'])


if __name__ == '__main__':
    main()
