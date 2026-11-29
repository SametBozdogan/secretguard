"""Final (v0.5) experiment: all 40 observed repos are development; 10 new repos are the final test.

Separate runner and output names so historical v0.2-v0.4 records are never
overwritten. Selection is deterministic (SHA-256 order of repository IDs) and
made before any detector change is measured on the new repositories.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

from .benchmark import dataset_path, digest, evaluate_development, line_labels, read_metadata
from .refinement import ROOT, write_new

PRIOR_MANIFESTS = [Path('experiments/creddata_manifest.json'),
                   Path('experiments/creddata_v0_3_manifest.json'),
                   Path('experiments/creddata_v0_4_manifest.json')]
MANIFEST = Path('experiments/creddata_final_manifest.json')
FREEZE = Path('experiments/final_freeze.json')
FROZEN_FINAL = Path('experiments/frozen_v0_5_scanner.py')
OUTPUT = Path('results/final_comparison.json')
DEV_OUTPUT = Path('results/final_development_comparison.json')
NEW_REPOS = 10
SELECTION = ('Next 10 repository IDs in SHA-256 order after excluding ALL 40 previously observed repos '
             '(three prior manifests). A repository with any referenced file missing from the local '
             'CredData copy is skipped and recorded, decided before any scan. No score-based selection.')


def observed():
    manifests = [json.loads(p.read_text(encoding='utf-8')) for p in PRIOR_MANIFESTS]
    repos = {}
    for manifest in manifests:
        for repo in manifest['repositories']:
            # Keep the record that carries full file hashes; later manifests repeat earlier ones.
            repos.setdefault(repo['id'], repo)
    hashes = {f['sha256'] for m in manifests for r in m['repositories'] for f in r['files']}
    return manifests, repos, hashes


def reserve():
    manifests, repos, old_hashes = observed()
    if len(repos) != 40:
        raise ValueError(f'Expected 40 observed repositories, found {len(repos)}')
    ids = sorted((p.stem for p in (ROOT/'meta').glob('*.csv')), key=lambda n: hashlib.sha256(n.encode()).hexdigest())
    candidates = [name for name in ids if name not in repos]
    selected, skipped_missing, fresh = [], [], []
    for name in candidates:
        if len(selected) == NEW_REPOS:
            break
        entries = read_metadata(ROOT, {name})[name]
        paths = sorted({row['FilePath'] for row in entries})
        if any(not dataset_path(ROOT, p).is_file() for p in paths):
            skipped_missing.append(name)
            continue
        records = []
        for relative in paths:
            source = dataset_path(ROOT, relative)
            sha = digest(source)
            records.append({'path': relative, 'sha256': sha, 'bytes': source.stat().st_size,
                            'excluded_cross_split_duplicate': sha in old_hashes})
        selected.append(name)
        fresh.append({'id': name, 'split': 'evaluation', 'metadata_sha256': digest(ROOT/'meta'/f'{name}.csv'),
                      'files': records})
    if len(fresh) != NEW_REPOS:
        raise ValueError('Not enough unseen repositories')
    development = [dict(r, split='development') for r in repos.values()]
    write_new(MANIFEST, {
        'schema': 1, 'creddata_commit': manifests[0]['creddata_commit'],
        'created_at': datetime.now(timezone.utc).isoformat(),
        'selection': SELECTION,
        'previous_manifest_hashes': {p.as_posix(): digest(p) for p in PRIOR_MANIFESTS},
        'development_policy': 'All 40 previously observed repositories (v0.2/v0.3/v0.4 development and test splits) '
                              'are development for v0.5. None of their scores is an independent v0.5 result.',
        'duplicate_policy': 'Exact SHA-256 file duplicates of ANY file in the 40 observed repositories are excluded '
                            'from the final test; near duplicates are not checked.',
        'skipped_repositories_missing_files': skipped_missing,
        'repositories': development + fresh,
    })
    print('Development repos:', len(development), '| final test repos:', len(fresh),
          '| final test files:', sum(len(r['files']) for r in fresh),
          '| exact duplicates excluded:', sum(f['excluded_cross_split_duplicate'] for r in fresh for f in r['files']),
          '| skipped (missing files):', len(skipped_missing))


def load_frozen(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.scan_text


def v04_detector():
    source = Path('experiments/frozen_v0_4_scanner.py')
    frozen = json.loads(Path('experiments/v0_4_freeze.json').read_text())
    if digest(source) != frozen['hashes']['secretguard/scanner.py']:
        raise ValueError('v0.4 snapshot changed')
    return load_frozen(source, 'secretguard_v04_frozen')


def development():
    from .scanner import scan_text
    from . import __version__
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    old = evaluate_development(ROOT, manifest, 'development', detector=v04_detector(), version='0.4.0')
    current = evaluate_development(ROOT, manifest, 'development', detector=scan_text, version=__version__)
    result = {'kind': 'development only: all 40 previously observed repositories; used for v0.5 tuning',
              'manifest_sha256': digest(MANIFEST), 'detector_sha256': digest(Path('secretguard/scanner.py')),
              'created_at': datetime.now(timezone.utc).isoformat(),
              'versions': {'0.4.0': old, __version__: current}}
    DEV_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    DEV_OUTPUT.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    for version, record in result['versions'].items():
        print(version, {mode: {k: m[k] for k in ['tp', 'fp', 'fn', 'unlabeled_predicted_lines', 'f1_labeled']}
                        for mode, m in record['modes'].items()})


FROZEN_FILES = ['secretguard/__init__.py', 'secretguard/scanner.py', 'secretguard/benchmark.py',
                'secretguard/compare.py', 'secretguard/supplement.py', 'secretguard/final_eval.py',
                'experiments/frozen_v0_4_scanner.py', '.tools/gitleaks.exe', '.venv/Scripts/detect-secrets.exe',
                MANIFEST.as_posix()]


def freeze():
    """Record hashes of detector, scoring, runner, tools and split BEFORE the final test is scanned."""
    import shutil
    from . import __version__
    if OUTPUT.exists():
        raise ValueError('Final evaluation already exists; preserve results')
    hashes = {name: digest(Path(name)) for name in FROZEN_FILES}
    if FREEZE.exists():
        raise ValueError('Freeze already recorded; do not re-freeze')
    write_new(FREEZE, {'created_at': datetime.now(timezone.utc).isoformat(), 'secretguard_version': __version__,
                       'hashes': hashes,
                       'policy': 'v0.5 frozen after development-only tuning on 40 observed repos. Compare v0.4 and v0.5 '
                                 'with Gitleaks and detect-secrets on identical new inputs. One run; no tuning after it.'})
    shutil.copyfile('secretguard/scanner.py', FROZEN_FINAL)
    print('Frozen:', FREEZE, 'version', __version__)


def evaluate():
    from .compare import compare
    from .scanner import finding_lines, scan_text
    from .supplement import views
    if OUTPUT.exists():
        raise ValueError('Final evaluation already exists; preserve results')
    frozen = json.loads(FREEZE.read_text(encoding='utf-8'))
    current = {name: digest(Path(name)) for name in FROZEN_FILES}
    if frozen['hashes'] != current:
        raise ValueError('Frozen files changed: ' + ', '.join(k for k in current if frozen['hashes'].get(k) != current[k]))
    if digest(FROZEN_FINAL) != frozen['hashes']['secretguard/scanner.py']:
        raise ValueError('Frozen v0.5 snapshot differs')
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    old = evaluate_development(ROOT, manifest, 'evaluation', detector=v04_detector(), version='0.4.0')
    os.environ['PATH'] = str(Path('.venv/Scripts').resolve()) + os.pathsep + os.environ.get('PATH', '')
    result = compare(ROOT, MANIFEST, str(Path('.tools/gitleaks.exe').resolve()), split='evaluation')
    result['previous_version_same_inputs'] = old
    result['freeze_sha256'] = digest(FREEZE)
    result['final_runner_sha256'] = digest(Path(__file__))
    result['completed_at'] = datetime.now(timezone.utc).isoformat()
    repos = [r for r in manifest['repositories'] if r['split'] == 'evaluation']
    entries = read_metadata(ROOT, {r['id'] for r in repos})
    records = [f for r in repos for f in r['files'] if not f.get('excluded_cross_split_duplicate')]
    allowed = {f['path'] for f in records}
    rows = [r for group in entries.values() for r in group if r['FilePath'] in allowed]
    skipped = {f['path'] for f in result['secretguard']['skipped_files']}
    texts = {f['path']: dataset_path(ROOT, f['path']).read_text(encoding='utf-8-sig') for f in records if f['path'] not in skipped}
    result['label_summary'] = dict(Counter(r['GroundTruth'] for r in rows))
    result['supplementary_views'] = {}
    for version, detector in [('0.4.0', v04_detector()), ('0.5.0', scan_text)]:
        for mode in ['regex', 'regex_entropy', 'filtered']:
            predictions = {(f.path, n) for path, text in texts.items() for f in detector(text, path, mode) for n in finding_lines(f)}
            result['supplementary_views'][f'{version} {mode}'] = views(rows, predictions)
    for name, record in result['external_tools'].items():
        if record['status'] == 'complete':
            predictions = {(f['path'], n) for f in record['findings'] for n in range(f['line'], f['end_line'] + 1)}
            result['supplementary_views'][name] = views(rows, predictions)
    write_new(OUTPUT, result)
    print('Final evaluation:', result['status'], '| files:', result['input_files'])
    for name, v in result['supplementary_views'].items():
        print(name, 'non-PEM', {k: v['non_pem_lines'][k] for k in ['tp', 'fp', 'fn', 'f1_labeled']},
              '| PEM blocks', {k: v['pem_blocks'][k] for k in ['tp', 'fn']})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['reserve', 'development', 'freeze', 'evaluate'])
    args = parser.parse_args()
    {'reserve': reserve, 'development': development, 'freeze': freeze, 'evaluate': evaluate}[args.operation]()


if __name__ == '__main__':
    main()
