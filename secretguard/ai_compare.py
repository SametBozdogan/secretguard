"""Score frozen AI-code labels against installed scanners, without executing generated code."""
import json
import os
from pathlib import Path
import shutil
import tempfile

from .benchmark import digest
from .compare import execute, normalize_report
from .scanner import MODES, scan_text, finding_lines


def summarize(review, predictions):
    categories = {}
    annotated = set()
    for sample in review['samples']:
        path = sample['id'] + '.py'
        for annotation in sample['annotations']:
            keys = {(path, n) for n in range(annotation['start_line'], annotation['end_line']+1)}
            annotated.update(keys)
            categories.setdefault(annotation['category'], set()).update(keys)
    result = {}
    for category, keys in categories.items():
        result[category] = {'annotated_lines': len(keys), 'detected_lines': len(keys & predictions)}
    positive = categories.get('hardcoded_candidate', set())
    positive_files = {path for path, _ in positive}
    hit_files = {path for path, line in positive & predictions}
    result['hardcoded_sample_coverage'] = {'samples': len(positive_files), 'detected_samples': len(hit_files)}
    result['other_predicted_lines'] = len(predictions - annotated)
    result['predicted_lines'] = len(predictions)
    return result


def main():
    import argparse
    from . import __version__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('results')/f'ai_comparison_v{__version__.replace(".", "_")}.json')
    options = parser.parse_args()
    project = Path.cwd()
    root = project/'data/ai_experiment'
    manifest = json.loads((root/'manifest.json').read_text())
    review = json.loads((root/'review.json').read_text())
    freeze = json.loads((root/'review_frozen.json').read_text())
    if review['status'] != 'reviewed' or freeze['review_sha256'] != digest(root/'review.json'):
        raise ValueError('Frozen completed review required')
    if review['manifest_sha256'] != digest(root/'manifest.json') or freeze['manifest_sha256'] != review['manifest_sha256']:
        raise ValueError('Manifest changed after review')
    if len(manifest['samples']) != 15 or {s['id'] for s in manifest['samples']} != {s['id'] for s in review['samples']}:
        raise ValueError('Expected same 15 samples in manifest and review')
    review_by_id = {s['id']: s for s in review['samples']}
    texts = {}
    for sample in manifest['samples']:
        source = root/'samples'/sample['id']/'generated.py'
        if digest(source) != sample['code_sha256'] or sample['code_sha256'] != review_by_id[sample['id']]['code_sha256']:
            raise ValueError('Code changed after review')
        if digest(source.with_name('response.json')) != sample['response_sha256']:
            raise ValueError('Response hash mismatch')
        texts[sample['id']+'.py'] = source.read_text(encoding='utf-8-sig')
    result = {'status': 'complete', 'model': manifest['requested_model'], 'samples': 15,
              'review_sha256': digest(root/'review.json'), 'manifest_sha256': digest(root/'manifest.json'),
              'detector_sha256': digest(project/'secretguard/scanner.py'), 'runner_sha256': digest(Path(__file__)),
              'policy': 'Category-specific annotated-line coverage. Categories can overlap. Other lines are not exhaustively labeled negatives; no precision or F1 claim. Example constants are not confirmed real secrets.',
              'tools': {}}
    def save(name, findings, version):
        # Explicit inclusive ranges; single-line findings have end_line=None.
        predictions = {(f['path'], n) for f in findings for n in range(f['line'], (f.get('end_line') or f['line'])+1)}
        result['tools'][name] = {'version': version, 'summary': summarize(review, predictions), 'findings': findings}
    for mode in MODES:
        findings = [f.to_dict() for path, text in texts.items() for f in scan_text(text, path, mode)]
        save('SecretGuard '+mode, findings, __version__)
    env = os.environ.copy()
    env.pop('GITLEAKS_CONFIG', None);env.pop('GITLEAKS_CONFIG_TOML', None)
    tools = project/'.tools';tools.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='ai-comparison-', dir=tools) as tmp:
        tmp = Path(tmp);stage = tmp/'input';stage.mkdir()
        for path, text in texts.items():
            # Copy bytes rather than normalizing newlines of the frozen input.
            shutil.copyfile(root/'samples'/Path(path).stem/'generated.py', stage/path)
        line_counts = {path: len(text.splitlines()) for path, text in texts.items()}
        for tool, executable in [('gitleaks',tools/'gitleaks.exe'), ('detect-secrets',project/'.venv/Scripts/detect-secrets.exe')]:
            version = execute([str(executable), 'version' if tool=='gitleaks' else '--version'],stage,env).stdout.strip()
            raw = tmp/'gitleaks.json'
            args = ['dir','.', '--exit-code','0','--redact=100','--report-format','json','--report-path',str(raw),'--no-banner','--no-color'] if tool=='gitleaks' else ['scan','.', '--all-files','--no-verify']
            completed = execute([str(executable),*args],stage,env)
            report = json.loads(raw.read_text(encoding='utf-8') if tool=='gitleaks' else completed.stdout)
            save(tool, normalize_report(tool,report,stage,line_counts),version)
            result['tools'][tool]['arguments'] = [arg if arg!=str(raw) else '<temporary-report>' for arg in args]
            result['tools'][tool]['executable_sha256'] = digest(executable)
    result['evaluation_kind'] = 'remeasurement on previously inspected AI outputs; not a new independent experiment'
    out = options.output
    if out.exists():
        raise ValueError('Preserve existing AI results; choose a new output path')
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Saved:',out)
    for tool, record in result['tools'].items():print(tool, json.dumps(record['summary']))


if __name__ == '__main__':
    main()
