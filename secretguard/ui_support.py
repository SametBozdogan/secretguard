"""Presentation helpers shared by the local UI and its tests."""
import csv
import io
import json
from pathlib import Path
from .benchmark import digest

MODE_NAMES = {'regex': 'Regex', 'regex_entropy': 'Regex + entropi', 'filtered': 'Regex + entropi + filtre'}
EXPLANATIONS = {
    'assignment': 'Sırla ilişkili bir alana sabit metin atanmış.',
    'config_assignment': 'Yapılandırmada tırnaksız sabit değer bulunmuş.',
    'key_entropy': 'Key alanındaki değer uzunluk ve rastgelelik eşiğini aşıyor.',
    'entropy': 'Değer rastgelelik eşiğini aşıyor; elle inceleme gerekir.',
    'url_password': 'Bağlantı adresinin kullanıcı bilgisi bölümünde parola var.',
    'pem_private_key': 'PEM özel anahtar bloğu bulundu.',
    'aws_access_key': 'AWS erişim anahtarı biçimine uyuyor.',
    'github_token': 'GitHub token biçimine uyuyor.',
    'sql_password': 'SQL kullanıcı tanımında sabit parola bulunmuş.',
    'command_password': 'Komut satırında doğrudan parola verilmiş.',
    'password_mapping': 'Sözlükteki sabit değer parola girdisiyle karşılaştırılıyor.',
    'crypto_key': 'Kriptografik işlem bağlamında tırnaksız onaltılık anahtar bulundu.',
    'basic_auth': 'Basic başlığında kodlanmış kullanıcı/parola çifti bulundu.',
    'bearer_token': 'Bearer başlığında doğrudan sabit token bulunmuş.',
    'jwt': 'JSON başlık ve yük yapısına uyan imzalı JWT adayı bulundu.',
    'key_call': 'Anahtar ayarlama çağrısına sabit metin verilmiş.',
    'hex_option': 'OpenSSL tarzı hexkey/hexsalt seçeneğinde sabit onaltılık değer var.',
}
# Each reserved evaluation experiment: (result, manifest, freeze) relative to the project.
EXPERIMENTS = {
    '0.3.0': ('results/v0_3_fresh_comparison.json', 'experiments/creddata_v0_3_manifest.json', 'experiments/v0_3_freeze.json'),
    '0.4.0': ('results/v0_4_fresh_comparison.json', 'experiments/creddata_v0_4_manifest.json', 'experiments/v0_4_freeze.json'),
    '0.5.0': ('results/final_comparison.json', 'experiments/creddata_final_manifest.json', 'experiments/final_freeze.json'),
}
RESERVED_MANIFESTS = ('experiments/creddata_manifest.json', 'experiments/creddata_v0_3_manifest.json',
                      'experiments/creddata_v0_4_manifest.json', 'experiments/creddata_final_manifest.json')


def finding_rows(report):
    return [{'Dosya': f['path'], 'Başlangıç satırı': f['line'],
             'Bitiş satırı': f.get('end_line') or f['line'], 'Sütun': f['column'],
             'Değer': '[REDACTED]', 'Yöntem': ', '.join(f['methods']),
             'Açıklama': ' '.join(EXPLANATIONS.get(m, m) for m in f['methods'])}
            for f in report['findings']]


def csv_bytes(rows):
    output = io.StringIO(newline='')
    if rows:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        # Prevent spreadsheet formula evaluation for user-controlled filenames.
        writer.writerows({k: "'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v
                         for k, v in row.items()} for row in rows)
    return output.getvalue().encode('utf-8-sig')


def check_target(target, project):
    path = Path(target).expanduser()
    if not path.is_absolute():
        path = project / path
    path = path.resolve()
    if not path.is_dir():
        raise ValueError('Mevcut bir klasör yolu girin.')
    for manifest_path in (project / name for name in RESERVED_MANIFESTS):
        if not manifest_path.exists():
            continue
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        for repo in manifest['repositories']:
            if repo['split'] != 'evaluation':
                continue
            reserved = (project / 'data/external/CredData/data' / repo['id']).resolve()
            if path == reserved or reserved.is_relative_to(path) or path.is_relative_to(reserved):
                raise ValueError('Bu klasör ayrılmış değerlendirme verisini içeriyor. Demo veya geliştirme klasörü seçin.')
    return path


def load_comparison(project, view, split='development'):
    if split not in {'development', 'evaluation'}:
        raise ValueError('Unknown data split')
    base_path = project / ('results/tool_comparison.json' if split == 'development' else 'results/heldout_comparison.json')
    base = json.loads(base_path.read_text(encoding='utf-8'))
    if base['status'] != 'complete':
        raise ValueError('Araç karşılaştırması henüz tamamlanmamış.')
    manifest = project / 'experiments/creddata_manifest.json'
    if base['manifest_sha256'] != digest(manifest):
        raise ValueError('Karşılaştırma farklı bir veri seçimine ait.')
    if view == 'Tüm etiketli satırlar':
        metrics = {'SecretGuard ' + MODE_NAMES[m]: v for m, v in base['secretguard']['modes'].items()}
        metrics.update({k: v['metrics'] for k, v in base['external_tools'].items()})
    else:
        supplement = json.loads((project / ('results/supplementary_comparison.json' if split == 'development' else 'results/heldout_supplementary.json')).read_text(encoding='utf-8'))
        if supplement['comparison_sha256'] != digest(base_path):
            raise ValueError('Ek ölçüm güncel karşılaştırmayla eşleşmiyor; yeniden oluşturulmalı.')
        key = 'non_pem_lines' if view == 'PEM dışı satırlar' else 'pem_blocks'
        metrics = {('SecretGuard ' + MODE_NAMES[name.removeprefix('SecretGuard ')])
                   if name.startswith('SecretGuard ') else name: values[key]
                   for name, values in supplement['tools'].items()}
    rows = []
    for name, values in metrics.items():
        rows.append({'Araç / yöntem': name, 'TP': values['tp'], 'FP': values['fp'], 'FN': values['fn'],
                     **{label: round(values[key] * 100, 2) if values[key] is not None else None
                        for label, key in [('Precision (%)', 'precision_labeled'), ('Recall (%)', 'recall_labeled'), ('F1 (%)', 'f1_labeled')]},
                     'Etiketsiz bulgu': values['unlabeled_predicted_lines']})
    historical = base['secretguard']['detector_sha256'] != digest(project / 'secretguard/scanner.py')
    return rows, historical


def load_fresh_comparison(project, view, version='0.3.0'):
    if version not in EXPERIMENTS:
        raise ValueError('Unknown experiment version')
    result_path, manifest, freeze = (project / name for name in EXPERIMENTS[version])
    result = json.loads(result_path.read_text(encoding='utf-8'))
    if result['status'] != 'complete' or result['manifest_sha256'] != digest(manifest) or result['freeze_sha256'] != digest(freeze):
        raise ValueError('New evaluation provenance mismatch')
    key = 'non_pem_lines' if view == 'PEM dışı satırlar' else 'pem_blocks'
    metrics = {}
    for record in [result['previous_version_same_inputs'], result['secretguard']]:
        version = record['secretguard_version']
        for mode in MODE_NAMES:
            metrics[f'v{version} {MODE_NAMES[mode]}'] = (record['modes'][mode] if view == 'Tüm etiketli satırlar'
                else result['supplementary_views'][f'{version} {mode}'][key])
    for name, record in result['external_tools'].items():
        metrics[name] = record['metrics'] if view == 'Tüm etiketli satırlar' else result['supplementary_views'][name][key]
    rows = [{'Araç / yöntem': name, 'TP': values['tp'], 'FP': values['fp'], 'FN': values['fn'],
             **{label: round(values[k]*100, 2) if values[k] is not None else None
                for label, k in [('Precision (%)','precision_labeled'), ('Recall (%)','recall_labeled'), ('F1 (%)','f1_labeled')]},
             'Etiketsiz bulgu': values['unlabeled_predicted_lines']} for name, values in metrics.items()]
    return rows, result, result['secretguard']['detector_sha256'] != digest(project/'secretguard/scanner.py')


def load_ai_comparison(project, version='0.2.0'):
    if version not in {'0.2.0','0.3.0','0.4.0','0.5.0'}:
        raise ValueError('Unknown detector version')
    filename = 'ai_comparison.json' if version == '0.2.0' else f'ai_comparison_v{version.replace(".","_")}.json'
    result = json.loads((project/'results'/filename).read_text(encoding='utf-8'))
    root = project/'data/ai_experiment'
    if result['status'] != 'complete' or result['review_sha256'] != digest(root/'review.json') or result['manifest_sha256'] != digest(root/'manifest.json'):
        raise ValueError('AI experiment provenance mismatch')
    frozen = json.loads((root/'review_frozen.json').read_text(encoding='utf-8'))
    if frozen['review_sha256'] != result['review_sha256'] or frozen['manifest_sha256'] != result['manifest_sha256']:
        raise ValueError('AI review freeze mismatch')
    rows = []
    for name, record in result['tools'].items():
        values = record['summary']
        rows.append({'Araç / yöntem': ('SecretGuard '+MODE_NAMES[name.removeprefix('SecretGuard ')]) if name.startswith('SecretGuard ') else name,
                     'Bulunan sabit aday satırı (5)': values['hardcoded_candidate']['detected_lines'],
                     'Bulunan pozitif dosya (4)': values['hardcoded_sample_coverage']['detected_samples'],
                     'Yer tutucu uyarısı (7 satır)': values['placeholder']['detected_lines'],
                     'Dış kaynak referansında uyarı (12 satır)': values['external_secret_reference']['detected_lines'],
                     'Diğer bulgu satırı': values['other_predicted_lines']})
    return rows, result['model'], result['detector_sha256'] != digest(project/'secretguard/scanner.py')
