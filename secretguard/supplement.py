"""Supplementary PEM-block and non-PEM line evaluation; no detector tuning."""
import json
from pathlib import Path

from .benchmark import digest, read_metadata, line_labels, score
from .scanner import MODES, scan_text, finding_lines


def views(rows, predictions):
    labels = line_labels(rows)
    blocks = sorted({(r['FilePath'], int(r['LineStart']), int(r['LineEnd']))
                     for r in rows if 'PEM Private Key' in r.get('Category', '')})
    covered = set()
    block_labels, block_predictions = {}, set()
    for index, (path, start, end) in enumerate(blocks):
        keys = {(path, line) for line in range(start, end + 1)}
        if covered & keys:
            raise ValueError('Overlapping PEM annotations need manual resolution')
        covered.update(keys)
        values = set().union(*(labels.get(k, set()) for k in keys))
        key = ('pem-block', index)
        block_labels[key] = values
        if keys & predictions:
            block_predictions.add(key)
    nonpem = {key: value for key, value in labels.items() if key not in covered}
    remaining_predictions = predictions - covered
    # Prefix line keys to keep them distinct from block identities.
    mixed_labels = {('line', *key): value for key, value in nonpem.items()}
    mixed_labels.update(block_labels)
    mixed_predictions = {('line', *key) for key in remaining_predictions} | block_predictions
    return {
        'pem_blocks': score(block_labels, block_predictions),
        'non_pem_lines': score(nonpem, remaining_predictions),
        'pem_collapsed_mixed_units': score(mixed_labels, mixed_predictions),
        'pem_annotation_blocks': len(blocks), 'pem_annotation_lines': len(covered),
    }


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["development", "evaluation"], default="development")
    args = parser.parse_args()
    split = args.split
    root = Path('data/external/CredData')
    manifest_path = Path('experiments/creddata_manifest.json')
    comparison_path = Path('results/tool_comparison.json' if split == 'development' else 'results/heldout_comparison.json')
    manifest = json.loads(manifest_path.read_text())
    comparison = json.loads(comparison_path.read_text())
    if comparison['status'] != 'complete' or comparison['manifest_sha256'] != digest(manifest_path):
        raise ValueError('Complete comparison with identical manifest required')
    if comparison['secretguard']['detector_sha256'] != digest(Path(__file__).with_name('scanner.py')):
        raise ValueError('Detector has changed since comparison')
    repos = [r for r in manifest['repositories'] if r['split'] == split]
    entries = read_metadata(root, {r['id'] for r in repos})
    rows, texts = [], {}
    skipped_paths = {item['path'] for item in comparison['secretguard']['skipped_files']}
    for repo in repos:
        if digest(root/'meta'/f"{repo['id']}.csv") != repo['metadata_sha256']:
            raise ValueError('Metadata hash mismatch')
        excluded = {f['path'] for f in repo['files'] if f.get('excluded_cross_split_duplicate')}
        rows.extend(row for row in entries[repo['id']] if row['FilePath'] not in excluded)
        for record in repo['files']:
            if record.get('excluded_cross_split_duplicate'):
                continue
            path = root/record['path']
            if digest(path) != record['sha256']:
                raise ValueError('Data hash mismatch')
            if record['path'] in skipped_paths:
                continue
            texts[record['path']] = path.read_text(encoding='utf-8-sig')
    output = {'split': split, 'evaluation_split_scanned': split == 'evaluation',
              'comparison_sha256': digest(comparison_path), 'manifest_sha256': digest(manifest_path),
              'supplement_code_sha256': digest(Path(__file__)),
              'secretguard_skipped_paths': sorted(skipped_paths),
              'policy': 'Unique PEM annotation ranges become one unit; any predicted line overlapping the block detects it. Other units remain unique file/line, not individual credentials. Conflicting labels excluded.',
              'tools': {}}
    for mode in MODES:
        predictions = {(f.path, line) for path, text in texts.items()
                       for f in scan_text(text, path, mode) for line in finding_lines(f)}
        if score(line_labels(rows), predictions) != {k: comparison['secretguard']['modes'][mode][k] for k in score(line_labels(rows), predictions)}:
            raise ValueError('Reproduced SecretGuard metrics differ')
        output['tools']['SecretGuard '+mode] = views(rows, predictions)
    for tool, record in comparison['external_tools'].items():
        predictions = {(f['path'], line) for f in record['findings']
                       for line in range(f['line'], f['end_line']+1)}
        if score(line_labels(rows), predictions) != record['metrics']:
            raise ValueError('External report metrics differ')
        output['tools'][tool] = views(rows, predictions)
    target = Path('results/supplementary_comparison.json' if split == 'development' else 'results/heldout_supplementary.json')
    target.write_text(json.dumps(output, indent=2)+'\n', encoding='utf-8')
    print('Saved:', target)
    for tool, values in output['tools'].items():
        print(tool, json.dumps(values))


if __name__ == '__main__':
    main()
