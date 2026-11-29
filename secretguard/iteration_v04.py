"""v0.4: explicitly reuse observed v0.3 data for development; reserve new test repos."""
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
from .refinement import ROOT, write_new
from .scanner import scan_text, finding_lines
from .supplement import views

MANIFEST = Path('experiments/creddata_v0_4_manifest.json')
FREEZE = Path('experiments/v0_4_freeze.json')
OUTPUT = Path('results/v0_4_fresh_comparison.json')


def v03_detector():
    source = Path('experiments/frozen_v0_3_scanner.py')
    frozen = json.loads(Path('experiments/v0_3_freeze.json').read_text())
    if digest(source) != frozen['hashes']['secretguard/scanner.py']:
        raise ValueError('v0.3 snapshot changed')
    spec = importlib.util.spec_from_file_location('secretguard_v03_frozen', source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.scan_text


def prepare():
    paths = [Path('experiments/creddata_manifest.json'), Path('experiments/creddata_v0_3_manifest.json')]
    originals = [json.loads(p.read_text()) for p in paths]
    observed = [r for m in originals for r in m['repositories']]
    used = {r['id'] for r in observed}
    old_hashes = {f['sha256'] for r in observed for f in r['files']}
    ids = sorted((p.stem for p in (ROOT/'meta').glob('*.csv')),
                 key=lambda name: hashlib.sha256(name.encode()).hexdigest())
    selected = [name for name in ids if name not in used][:10]
    entries = read_metadata(ROOT, set(selected))
    # Development is original 10 + the now-observed v0.3 evaluation 10.
    development = [dict(r, split='development') for r in originals[0]['repositories'] if r['split']=='development']
    development += [dict(r, split='development') for r in originals[1]['repositories']]
    fresh = []
    for name in selected:
        records = []
        for relative in sorted({row['FilePath'] for row in entries[name]}):
            source = ROOT/relative
            sha = digest(source)
            records.append({'path':relative,'sha256':sha,'bytes':source.stat().st_size,
                            'excluded_cross_split_duplicate':sha in old_hashes})
        fresh.append({'id':name,'split':'evaluation', 'metadata_sha256':digest(ROOT/'meta'/f'{name}.csv'),'files':records})
    if len(fresh)!=10:
        raise ValueError('Ten new repos required')
    write_new(MANIFEST, {'schema':1,'creddata_commit':originals[0]['creddata_commit'],
                        'created_at':datetime.now(timezone.utc).isoformat(),
                        'selection':'Next 10 SHA-256-ordered repository IDs excluding all prior 30; no score-based replacement.',
                        'previous_manifest_hashes':{p.as_posix():digest(p) for p in paths},
                        'development_policy':'Original development 10 plus previously observed v0.3 evaluation 10. The latter are no longer independent for v0.4.',
                        'duplicate_policy':'Exact file duplicates of ANY prior 30 excluded from new evaluation; near duplicates not checked.',
                        'repositories':development+fresh})
    print('Development repos:',len(development),'new evaluation repos:',len(fresh),
          'new referenced files:',sum(len(r['files']) for r in fresh))


def measure(split):
    manifest = json.loads(MANIFEST.read_text())
    old = evaluate_development(ROOT, manifest, split, detector=v03_detector(), version='0.3.0')
    current = evaluate_development(ROOT, manifest, split, version='0.4.0')
    return old, current


def development():
    old, current = measure('development')
    result={'kind':'development; both original 10 and observed v0.3 evaluation 10 used for tuning',
            'manifest_sha256':digest(MANIFEST),'detector_sha256':digest(Path('secretguard/scanner.py')),
            'versions':{'0.3.0':old,'0.4.0':current}}
    Path('results/v0_4_development_comparison.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    for version, record in result['versions'].items():
        print(version,{mode:{k:m[k] for k in ['tp','fp','fn','f1_labeled']} for mode,m in record['modes'].items()})


def evaluate():
    if OUTPUT.exists():
        raise ValueError('Evaluation already exists; preserve results')
    files=[Path(name) for name in ['secretguard/scanner.py','secretguard/benchmark.py','secretguard/compare.py',
            'secretguard/iteration_v04.py','secretguard/supplement.py','experiments/frozen_v0_3_scanner.py',
            '.tools/gitleaks.exe','.venv/Scripts/detect-secrets.exe']]+[MANIFEST]
    hashes={p.as_posix():digest(p) for p in files}
    if FREEZE.exists():
        if json.loads(FREEZE.read_text())['hashes']!=hashes:
            raise ValueError('Frozen files changed')
    else:
        write_new(FREEZE,{'created_at':datetime.now(timezone.utc).isoformat(),'hashes':hashes,
                          'policy':'v0.4 frozen before new test; compare v0.3 and v0.4 on identical new inputs. No tuning after opening this test.'})
        shutil.copyfile('secretguard/scanner.py','experiments/frozen_v0_4_scanner.py')
    manifest=json.loads(MANIFEST.read_text())
    old=evaluate_development(ROOT,manifest,'evaluation',detector=v03_detector(),version='0.3.0')
    os.environ['PATH']=str(Path('.venv/Scripts').resolve())+os.pathsep+os.environ.get('PATH','')
    result=compare(ROOT,MANIFEST,str(Path('.tools/gitleaks.exe').resolve()),split='evaluation')
    result['previous_version_same_inputs']=old
    result['current_settings']={'plaintext_config_suffixes_added':['.cnf','.txt','.md','.markdown','.npmrc'],
        'crypto_context_lines_each_side':8,'crypto_hex_length_range':[10,512],
        'filtered_crypto_hex_min_entropy':3.0,
        'auth_validation':'Basic requires decoded nonempty user:password; Bearer literal only',
        'jwt_validation':'JSON-object header/payload and non-none alg; no signature or account verification'}
    result['freeze_sha256']=digest(FREEZE)
    result['completed_at']=datetime.now(timezone.utc).isoformat()
    repos=[r for r in manifest['repositories'] if r['split']=='evaluation']
    entries=read_metadata(ROOT,{r['id'] for r in repos})
    records=[f for r in repos for f in r['files'] if not f.get('excluded_cross_split_duplicate')]
    allowed={f['path'] for f in records}
    rows=[r for group in entries.values() for r in group if r['FilePath'] in allowed]
    skipped={f['path'] for f in result['secretguard']['skipped_files']}
    texts={f['path']:(ROOT/f['path']).read_text(encoding='utf-8-sig') for f in records if f['path'] not in skipped}
    result['supplementary_views']={}
    for version,detector in [('0.3.0',v03_detector()),('0.4.0',scan_text)]:
        for mode in ['regex','regex_entropy','filtered']:
            predictions={(f.path,n) for path,text in texts.items() for f in detector(text,path,mode) for n in finding_lines(f)}
            result['supplementary_views'][f'{version} {mode}']=views(rows,predictions)
    for name, record in result['external_tools'].items():
        if record['status']=='complete':
            predictions={(f['path'],n) for f in record['findings'] for n in range(f['line'],f['end_line']+1)}
            result['supplementary_views'][name]=views(rows,predictions)
    write_new(OUTPUT,result)
    print('Fresh evaluation:',result['status'],'files:',result['input_files'])
    for name,v in result['supplementary_views'].items():
        print(name,{k:v['non_pem_lines'][k] for k in ['tp','fp','fn','f1_labeled']})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['prepare','development','evaluate'])
    args=parser.parse_args()
    {'prepare':prepare,'development':development,'evaluate':evaluate}[args.operation]()


if __name__=='__main__':main()
