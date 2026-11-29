"""v0.3 development and one-shot comparison on the next unseen repositories.

Old reports are never overwritten. Selection is deterministic and independent
of detector scores. No code from the dataset is executed.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

from .benchmark import digest, evaluate_development, read_metadata
from .compare import compare
from .supplement import views
from .scanner import scan_text, finding_lines

MANIFEST = Path('experiments/creddata_v0_3_manifest.json')
OUTPUT = Path('results/v0_3_fresh_comparison.json')
FREEZE = Path('experiments/v0_3_freeze.json')
ROOT = Path('data/external/CredData')


def write_new(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def old_detector():
    path = Path('experiments/frozen_v0_2_scanner.py')
    frozen = json.loads(Path('experiments/heldout_freeze.json').read_text())
    hashes = {key.replace('\\', '/'): value for key, value in frozen['hashes'].items()}
    if digest(path) != hashes['secretguard/scanner.py']:
        raise ValueError('Historical detector hash mismatch')
    spec = importlib.util.spec_from_file_location('secretguard_v02_frozen', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.scan_text


def prepare():
    previous = json.loads(Path('experiments/creddata_manifest.json').read_text())
    used = {r['id'] for r in previous['repositories']}
    # Inspect repository IDs only to select; no labels or source contents yet.
    ids = sorted((p.stem for p in (ROOT/'meta').glob('*.csv')),
                 key=lambda name: hashlib.sha256(name.encode()).hexdigest())
    selected = [name for name in ids if name not in used][:10]
    if len(selected) != 10:
        raise ValueError('Ten new repositories required')
    entries = read_metadata(ROOT, set(selected))
    old_hashes = {f['sha256'] for r in previous['repositories'] for f in r['files']}
    repositories = []
    for name in selected:
        files = []
        for relative in sorted({r['FilePath'] for r in entries[name]}):
            source = ROOT/relative
            file_hash = digest(source)  # Fail on missing files, never replace a repo by its score.
            files.append({'path': relative, 'sha256': file_hash, 'bytes': source.stat().st_size,
                          'excluded_cross_split_duplicate': file_hash in old_hashes})
        repositories.append({'id': name, 'split': 'evaluation',
                             'metadata_sha256': digest(ROOT/'meta'/f'{name}.csv'), 'files': files})
    write_new(MANIFEST, {'schema': 1, 'creddata_commit': previous['creddata_commit'],
                        'created_at': datetime.now(timezone.utc).isoformat(),
                        'selection': 'Next 10 repository IDs in SHA-256 order after excluding all original 20; no score-based selection.',
                        'previous_manifest_sha256': digest(Path('experiments/creddata_manifest.json')),
                        'notes': ['Exclude exact file duplicates of ALL original 20 repos, not just development.',
                                  'Near-duplicate code is not checked.', 'Source and labels not opened for tuning.'],
                        'repositories': repositories})
    print('Reserved new evaluation repositories:', len(repositories),
          'files:', sum(len(r['files']) for r in repositories))


def development():
    manifest_path = Path('experiments/creddata_manifest.json')
    manifest = json.loads(manifest_path.read_text())
    results = {}
    for version, detector in [('0.2.0', old_detector()), ('0.3.0', scan_text)]:
        result = evaluate_development(ROOT, manifest, detector=detector, version=version)
        result['detector_sha256'] = digest(Path('experiments/frozen_v0_2_scanner.py') if version == '0.2.0' else Path('secretguard/scanner.py'))
        results[version] = result
    out = Path('results/v0_3_development_comparison.json')
    out.write_text(json.dumps({'kind': 'development; used for tuning, not independent',
                               'manifest_sha256': digest(manifest_path), 'versions': results}, indent=2)+'\n', encoding='utf-8')
    for version, result in results.items():
        for mode, metrics in result['modes'].items():
            print(version, mode, {k: metrics[k] for k in ['tp', 'fp', 'fn', 'f1_labeled']})


def evaluate():
    if OUTPUT.exists():
        raise ValueError('Fresh evaluation already exists; preserve it. Do not tune on it.')
    files = [Path(p) for p in ['secretguard/scanner.py', 'secretguard/benchmark.py',
                              'secretguard/compare.py', 'secretguard/refinement.py',
                              'secretguard/supplement.py', 'experiments/frozen_v0_2_scanner.py']]
    files += [MANIFEST, Path('.tools/gitleaks.exe'), Path('.venv/Scripts/detect-secrets.exe')]
    hashes = {p.as_posix(): digest(p) for p in files}
    if FREEZE.exists():
        if json.loads(FREEZE.read_text())['hashes'] != hashes:
            raise ValueError('Files changed after new evaluation freeze')
    else:
        write_new(FREEZE, {'created_at': datetime.now(timezone.utc).isoformat(), 'hashes': hashes,
                           'policy': 'Freeze v0.3 before opening new repositories; compare both versions on identical new inputs. No further tuning on these results.'})
        shutil.copyfile('secretguard/scanner.py', 'experiments/frozen_v0_3_scanner.py')
    manifest = json.loads(MANIFEST.read_text())
    previous = evaluate_development(ROOT, manifest, 'evaluation', detector=old_detector(), version='0.2.0')
    os.environ['PATH'] = str(Path('.venv/Scripts').resolve()) + os.pathsep + os.environ.get('PATH', '')
    result = compare(ROOT, MANIFEST, str(Path('.tools/gitleaks.exe').resolve()), split='evaluation')
    result['previous_version_same_inputs'] = previous
    result['freeze_sha256'] = digest(FREEZE)
    result['completed_at'] = datetime.now(timezone.utc).isoformat()
    # Retain separate non-PEM views for the same source of multiline bias as v0.2.
    entries = read_metadata(ROOT, {r['id'] for r in manifest['repositories']})
    records = [f for r in manifest['repositories'] for f in r['files'] if not f['excluded_cross_split_duplicate']]
    allowed = {f['path'] for f in records}
    rows = [row for group in entries.values() for row in group if row['FilePath'] in allowed]
    skipped = {f['path'] for f in result['secretguard']['skipped_files']}
    texts = {f['path']: (ROOT/f['path']).read_text(encoding='utf-8-sig') for f in records if f['path'] not in skipped}
    result['supplementary_views'] = {}
    for version, detector in [('0.2.0', old_detector()), ('0.3.0', scan_text)]:
        for mode in ['regex', 'regex_entropy', 'filtered']:
            predictions = {(f.path, line) for path, text in texts.items() for f in detector(text, path, mode) for line in finding_lines(f)}
            result['supplementary_views'][f'{version} {mode}'] = views(rows, predictions)
    for name, record in result['external_tools'].items():
        if record['status'] == 'complete':
            predictions = {(f['path'], line) for f in record['findings'] for line in range(f['line'], f['end_line']+1)}
            result['supplementary_views'][name] = views(rows, predictions)
    write_new(OUTPUT, result)
    print('Fresh comparison:', result['status'], 'files:', result['input_files'])
    for version, record in [('0.2.0', previous), ('0.3.0', result['secretguard'])]:
        for mode, metrics in record['modes'].items():
            print(version, mode, {k: metrics[k] for k in ['tp', 'fp', 'fn', 'f1_labeled']})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['prepare', 'development', 'evaluate'])
    args = parser.parse_args()
    {'prepare': prepare, 'development': development, 'evaluate': evaluate}[args.operation]()


if __name__ == '__main__':
    main()
