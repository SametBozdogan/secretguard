"""Post-evaluation diagnostics; frozen detector and labels remain unchanged."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from .benchmark import digest, line_labels, read_metadata, score
from .scanner import scan_text, finding_lines


def analyze(project, split):
    comparison_path = project/('results/tool_comparison.json' if split=='development' else 'results/heldout_comparison.json')
    comparison = json.loads(comparison_path.read_text())
    if comparison['secretguard']['detector_sha256'] != digest(project/'secretguard/scanner.py'):
        raise ValueError('Frozen detector mismatch')
    manifest_path=project/'experiments/creddata_manifest.json'
    if comparison['manifest_sha256'] != digest(manifest_path):raise ValueError('Manifest mismatch')
    manifest=json.loads(manifest_path.read_text());root=project/'data/external/CredData'
    repos=[r for r in manifest['repositories'] if r['split']==split]
    entries=read_metadata(root,{r['id'] for r in repos})
    rows=[];predictions=set();methods=defaultdict(set);file_repos={};skipped={r['path'] for r in comparison['secretguard']['skipped_files']}
    suffixes=Counter();annotations=Counter();byrepo={};categories=defaultdict(set)
    for repo in repos:
        if digest(root/'meta'/f"{repo['id']}.csv")!=repo['metadata_sha256']:raise ValueError('Metadata mismatch')
        excluded={f['path'] for f in repo['files'] if f.get('excluded_cross_split_duplicate')}
        selected=[r for r in entries[repo['id']] if r['FilePath'] not in excluded];rows.extend(selected)
        for row in selected:
            for line in range(int(row['LineStart']),int(row['LineEnd'])+1):categories[(row['FilePath'],line)].update(row.get('Category','').split(':'))
        for record in repo['files']:
            if record['path'] in excluded:continue
            path=root/record['path'];file_repos[record['path']]=repo['id']
            if digest(path)!=record['sha256']:raise ValueError('Source mismatch')
            suffixes[path.suffix or '(no extension)']+=1
            if record['path'] in skipped:continue
            text=path.read_text(encoding='utf-8-sig')
            for finding in scan_text(text,record['path'],'filtered'):
                for line in finding_lines(finding):
                    key=(record['path'],line);predictions.add(key);methods[key].update(finding.methods)
    labels=line_labels(rows);metrics=score(labels,predictions)
    assert metrics=={key:comparison['secretguard']['modes']['filtered'][key] for key in metrics}
    cases=[];fp_rules=Counter();fn_categories=Counter();fp_categories=Counter()
    for key,values in labels.items():
        if values not in ({'T'},{'F'}):continue
        outcome='tp' if values=={'T'} and key in predictions else 'fn' if values=={'T'} else 'fp' if key in predictions else 'tn'
        repo=file_repos[key[0]];byrepo.setdefault(repo,Counter())[outcome]+=1
        annotations[next(iter(values))]+=1
        if outcome not in {'fp','fn'}:continue
        case={'path':key[0],'line':key[1],'outcome':outcome,'trigger_methods':sorted(methods[key]),'annotation_categories':sorted(categories[key]),'skipped_file':key[0] in skipped}
        cases.append(case)
        category=':'.join(sorted(categories[key])) or '(unspecified)'
        if outcome=='fp':fp_rules[' + '.join(sorted(methods[key]))]+=1;fp_categories[category]+=1
        else:fn_categories[category]+=1
    return {'split':split,'comparison_sha256':digest(comparison_path),'detector_sha256':digest(project/'secretguard/scanner.py'),
            'analysis_kind':'post-hoc explanation; no retuning', 'metrics':metrics,
            'file_extensions':dict(suffixes),'annotated_T_F_lines':dict(annotations),
            'fp_trigger_groups':dict(fp_rules),'fp_annotation_categories':dict(fp_categories),'fn_annotation_categories':dict(fn_categories),
            'by_repository':{k:dict(v) for k,v in byrepo.items()},'cases':cases,
            'caution':'Category describes dataset annotation; trigger group identifies matching detector rule, not verified semantic root cause. Category combinations are exact groups; each error counted once.'}


def main():
    project=Path.cwd();result={split:analyze(project,split) for split in ['development','evaluation']}
    out=project/'results/error_analysis.json';out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    for split,r in result.items():
        print(split,'FP rules',r['fp_trigger_groups'],'FN categories',r['fn_annotation_categories'])
    print('Saved:',out)


if __name__=='__main__':main()
