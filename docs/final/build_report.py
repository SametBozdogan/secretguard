"""Build docs/final/SecretGuard_Final_Rapor.docx from frozen result files.

Run from the project root with the documentation environment:
    .work-docs\\venv\\Scripts\\python.exe docs\\final\\build_report.py
then export to PDF: powershell -ExecutionPolicy Bypass -File docs\\final\\export_pdf.ps1
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
R = json.loads((ROOT / 'results/final_comparison.json').read_text(encoding='utf-8'))
DEV = json.loads((ROOT / 'results/final_development_comparison.json').read_text(encoding='utf-8'))
AI = json.loads((ROOT / 'results/ai_comparison_v0_5_0.json').read_text(encoding='utf-8'))
V4 = json.loads((ROOT / 'results/v0_4_fresh_comparison.json').read_text(encoding='utf-8'))
V3 = json.loads((ROOT / 'results/v0_3_fresh_comparison.json').read_text(encoding='utf-8'))
V2 = json.loads((ROOT / 'results/heldout_comparison.json').read_text(encoding='utf-8'))
TEAL, DARK, AMBER, SLATE = '#2F7F6F', '#16323A', '#E4A11B', '#6B7A8F'


def pct(v):
    return '–' if v is None else f'{v * 100:.2f}'.replace('.', ',')


def view(name, kind='non_pem_lines'):
    return R['supplementary_views'][name][kind]


doc = Document()
section = doc.sections[0]
section.page_height, section.page_width = Cm(29.7), Cm(21.0)
section.left_margin = section.right_margin = Cm(2.5)
section.top_margin = section.bottom_margin = Cm(2.3)
styles = doc.styles
styles['Normal'].font.name = 'Calibri'
styles['Normal'].font.size = Pt(11)
styles['Normal'].paragraph_format.space_after = Pt(5)
styles['Normal'].paragraph_format.line_spacing = 1.12
for level, size in [(1, 13.5), (2, 11.5)]:
    st = styles[f'Heading {level}']
    st.font.name = 'Cambria'
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor(0x16, 0x32, 0x3A)
    st.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    st.paragraph_format.space_after = Pt(3)

# Page number footer
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run()
for tag, text in [('begin', None), (None, 'PAGE'), ('end', None)]:
    if tag:
        el = OxmlElement('w:fldChar'); el.set(qn('w:fldCharType'), tag); run._r.append(el)
    else:
        el = OxmlElement('w:instrText'); el.set(qn('xml:space'), 'preserve'); el.text = text; run._r.append(el)
footer.runs[0].font.size = Pt(9)


def para(text, bold_prefix=None, size=None, italic=False, align=None):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix); r.bold = True
    r = p.add_run(text); r.italic = italic
    if size:
        for r in p.runs: r.font.size = Pt(size)
    if align:
        p.alignment = align
    return p


def bullets(items):
    for item in items:
        p = doc.add_paragraph(style='List Bullet')
        if isinstance(item, tuple):
            r = p.add_run(item[0]); r.bold = True; p.add_run(item[1])
        else:
            p.add_run(item)
        p.paragraph_format.space_after = Pt(2)


def shade(cell, hex_color):
    tc = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hex_color)
    tc.append(shd)


def table(header, rows, widths=None, caption=None, bold_rows=()):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ''
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9); r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, '16323A')
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(9); r.bold = k in bold_rows
            if i: cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if k % 2: shade(cells[i], 'EEF2F1')
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    for k, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr(); cant = OxmlElement('w:cantSplit'); trPr.append(cant)
        for c in row.cells:
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            # keep the whole (small) table and its caption on one page
            c.paragraphs[0].paragraph_format.keep_with_next = True
    if caption:
        p = para(caption, size=9, italic=True); p.paragraph_format.space_before = Pt(3)
    return t


def metric_row(name, m):
    return [name, m['tp'], m['fp'], m['fn'], pct(m['precision_labeled']), pct(m['recall_labeled']), pct(m['f1_labeled'])]


def figure(path, width_cm, caption):
    doc.add_picture(str(path), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(caption, size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)


# ---------- figures
plt.rcParams.update({'font.family': 'Calibri', 'font.size': 9})
names = [('SecretGuard v0.5\nfiltreli', '0.5.0 filtered'), ('SecretGuard v0.5\nregex+entropi', '0.5.0 regex_entropy'),
         ('SecretGuard v0.4\nfiltreli', '0.4.0 filtered'), ('Gitleaks\n8.30.1', 'gitleaks'), ('detect-secrets\n1.5.0', 'detect-secrets')]
fig, ax = plt.subplots(figsize=(6.6, 2.6), dpi=200)
width = 0.26
for j, (label, key, color) in enumerate([('Precision', 'precision_labeled', SLATE), ('Recall', 'recall_labeled', TEAL), ('F1', 'f1_labeled', AMBER)]):
    vals = [view(k)[key] * 100 for _, k in names]
    xs = [i + (j - 1) * width for i in range(len(names))]
    bars = ax.bar(xs, vals, width, label=label, color=color)
    for x, v in zip(xs, vals):
        ax.text(x, v + 1.2, f'{v:.0f}', ha='center', fontsize=7)
ax.set_xticks(range(len(names))); ax.set_xticklabels([n for n, _ in names], fontsize=8)
ax.set_ylim(0, 108); ax.set_ylabel('%'); ax.spines[['top', 'right']].set_visible(False)
ax.legend(ncol=3, frameon=False, fontsize=8, loc='upper center', bbox_to_anchor=(0.5, 1.13))
ax.yaxis.grid(True, color='#DDE3E1', linewidth=0.6); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / 'fig_final_results.png'); plt.close(fig)

# Architecture diagram
fig, ax = plt.subplots(figsize=(6.6, 1.9), dpi=200)
ax.set_xlim(0, 10); ax.set_ylim(0, 3); ax.axis('off')
boxes = [('Klasör\n(UTF-8, ≤1 MB)', 0.1), ('Kural tabanlı\ntespit', 2.1), ('Entropi\nadayları', 4.1), ('Bağlam\nfiltreleri', 6.1), ('Maskeli bulgu\nUI · JSON · CSV', 8.1)]
for i, (label, x) in enumerate(boxes):
    color = DARK if i == 4 else '#EEF2F1'
    ax.add_patch(matplotlib.patches.FancyBboxPatch((x, 1.2), 1.75, 1.3, boxstyle='round,pad=0.05', fc=color, ec=color))
    ax.text(x + 0.875, 1.85, label, ha='center', va='center', fontsize=8.5, color='white' if i == 4 else DARK, weight='bold')
    if i < 4:
        ax.annotate('', xy=(x + 2.0, 1.85), xytext=(x + 1.8, 1.85), arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.4))
for label, x0, x1, color in [('regex', 2.1, 3.85, SLATE), ('regex + entropi', 2.1, 5.85, TEAL), ('filtreli', 2.1, 7.85, AMBER)]:
    y = {'regex': 0.85, 'regex + entropi': 0.5, 'filtreli': 0.15}[label]
    ax.plot([x0, x1], [y, y], color=color, lw=3, solid_capstyle='round')
    ax.text(x1 + 0.1, y, label, va='center', fontsize=8, color=DARK)
ax.text(0.1, 0.5, 'Atlanan dosyalar\nnedeniyle raporlanır', fontsize=7.5, color=SLATE, va='center')
fig.tight_layout(); fig.savefig(OUT / 'fig_architecture.png'); plt.close(fig)

# ---------- document
title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = title.add_run('SecretGuard: Kaynak Kodda Sabit Kimlik Bilgisi Tespiti'); r.bold = True; r.font.size = Pt(18); r.font.name = 'Cambria'; r.font.color.rgb = RGBColor(0x16, 0x32, 0x3A)
para('Final Proje Raporu · BİL420/520 Introduction to Cybersecurity · Güz 2026', size=10.5)
para('Samet Bozdoğan (211101009) · Öğretim üyesi: Dr. Çağrı Burak Aslan · Aralık 2026', size=10.5)
p = para('Özet. ', None)
p.runs[0].bold = True
f5, re5, g, ds, f4 = view('0.5.0 filtered'), view('0.5.0 regex_entropy'), view('gitleaks'), view('detect-secrets'), view('0.4.0 filtered')
p.add_run(
    'SecretGuard, yerel klasörlerdeki kaynak kodda parola, API anahtarı ve token gibi sabit kimlik bilgilerini '
    'regex, Shannon entropisi ve bağlam filtreleriyle arayan, bulguları değer göstermeden raporlayan bir Python '
    'uygulamasıdır. Samsung CredData etiketli verisinde, her motor sürümü için önceden ayrılmış ve daha önce '
    f'görülmemiş bir bölümde, kurallar dondurulduktan sonra tek ölçüm yaptık. Final sürüm v0.5, 10 yeni repoya ait '
    f'{R["input_files"]} dosyada PEM dışı etiketli satırlarda %{pct(f5["precision_labeled"])} precision, '
    f'%{pct(f5["recall_labeled"])} recall ve %{pct(f5["f1_labeled"])} F1 elde etti. Aynı dosyalarda Gitleaks '
    f'%{pct(g["precision_labeled"])} precision ama %{pct(g["recall_labeled"])} recall, detect-secrets '
    f'%{pct(ds["f1_labeled"])} F1 verdi. v0.5 aynı girdilerde v0.4\'e göre küçük ama tutarlı biçimde iyileşti '
    f'({f5["tp"] - f4["tp"]:+d} TP, {f5["fp"] - f4["fp"]:+d} FP). Ücretsiz bir LLM\'in ürettiği 15 Python dosyasının '
    '4\'ünde koda yazılmış örnek kimlik bilgisi bulundu.')

doc.add_heading('1. Problem, amaç ve kapsam', 1)
para('Geliştiriciler test veya hız uğruna parola, API anahtarı ya da token\'ları doğrudan koda veya yapılandırma '
     'dosyalarına yazabilir. Depo kopyalandığında, paylaşıldığında ya da herkese açık bir platforma yüklendiğinde bu '
     'değerler de yayılır; bir veritabanı parolası veya bulut anahtarı yetkisiz erişime yol açabilir. Proje önerisinde '
     'hedeflenen kullanıcı, kodunu yayımlamadan önce kontrol etmek isteyen öğrenciler ve küçük ekiplerdir.')
para('Onaylanan öneriye göre amaçlar: (1) seçilen yerel klasördeki kaynak kod dosyalarını taramak; (2) olası parola, '
     'API anahtarı ve token\'ları bulmak; (3) regex ve entropi analizini kullanmak; (4) yaygın yer tutucuları eleyerek '
     'yanlış alarmı azaltmak; (5) bulguları dosya, satır, yöntem ve açıklamayla basit bir arayüzde göstermek ve değerleri '
     'maskelemek; (6) üç yöntemin doğruluğunu ölçmek. Ara değerlendirme geri bildirimiyle üç ek çalışma kapsama girdi: '
     'gerçek etiketli veri (CredData), aynı dosyalarda Gitleaks ve detect-secrets karşılaştırması, ücretsiz bir LLM\'in '
     'ürettiği kodun incelenmesi.')
para('Kapsam dışı bırakılanlar: Git geçmişi taraması, bulunan anahtarın çevrimiçi doğrulanması, bulut yükleme ve '
     'LLM tabanlı tespit motoru. Amaç ticari araçları geçmek değil, yöntemleri anlayan, çalışan ve dürüst ölçülmüş bir '
     'prototip üretmekti.')

doc.add_heading('2. İlgili araçlar ve yaklaşımlar', 1)
para('Sır tespitinde iki temel yaklaşım vardır. Kalıp tabanlı araçlar (ör. Gitleaks) sağlayıcıya özgü biçimleri '
     '(AWS anahtarı, GitHub token\'ı, özel anahtar blokları) ve anahtar sözcüklü atamaları düzenli ifadelerle arar; '
     'genellikle kural başına ek entropi veya izin listesi kontrolleri kullanır. Bu yaklaşım bilinen biçimlerde çok '
     'az yanlış alarm üretir ama "db_password = ..." gibi genel parolaları kaçırabilir. Eklenti tabanlı araçlar '
     '(ör. Yelp detect-secrets) anahtar sözcük, yüksek entropili dize ve sağlayıcı eklentilerini birleştirir ve '
     'sezgisel filtrelerle sonuç azaltır. Meli ve diğerlerinin GitHub çalışması, herkese açık depolarda sızan '
     'anahtarların yaygın olduğunu ve yayımlandıktan kısa süre sonra bulunabildiğini göstermiştir; bu, sızıntının '
     'yayımlamadan önce yakalanmasının önemini vurgular. Samsung CredData, araçları karşılaştırmak için satır '
     'aralığı düzeyinde T/F/X etiketli, farklı dillerden toplanmış bir veri setidir.')
para('SecretGuard bu iki yaklaşımı küçük ölçekte birleştirir: anahtar sözcüklü atama ve biçim kuralları, isteğe bağlı '
     'Shannon entropisi ve açıklanabilir bağlam filtreleri. Amaç her bulguda hangi kuralın neden tetiklendiğini '
     'göstermek ve aynı veri üzerinde hangi yaklaşımın hangi hatayı yaptığını ölçebilmektir.')

doc.add_heading('3. Tasarım ve uygulama', 1)
para('Uygulama Python 3.11 ile yazıldı; tespit motoru (secretguard/scanner.py) hem komut satırından hem yerel '
     'Streamlit arayüzünden çağrılır. Şekil 1 akışı, aşağıdaki maddeler adımları özetler:')
figure(OUT / 'fig_architecture.png', 15.0, 'Şekil 1. SecretGuard akışı; alt çizgiler üç modun hangi adımları kullandığını gösterir.')
bullets([
    ('Okuma: ', 'Klasör sembolik bağlantılar izlenmeden gezilir; .git, .venv, node_modules gibi dizinler atlanır. '
                'UTF-8 metin dosyaları okunur; 1 MB üzeri, binary veya çözülemeyen dosyalar nedeniyle birlikte "atlanan" '
                'olarak raporlanır. Test klasörleri topluca dışlanmaz.'),
    ('Kural tabanlı tespit (regex): ', 'Sırla ilişkili adlara yapılan atamalar (password, secret, token, api_key…; '
     'v0.5 ile camelCase/snake ayrıştırması), tırnaksız yapılandırma satırları, URL içindeki kullanıcı:parola, '
     'SQL IDENTIFIED BY / OpenSSL -pass, Basic/Bearer başlıkları, yapısı doğrulanan JWT, AWS ve GitHub token biçimleri, '
     'PEM özel anahtar blokları, kriptografik bağlamda onaltılık anahtarlar ve Python\'da parola karşılaştırmasında '
     'kullanılan sözlükler (AST ile, kod çalıştırılmadan).'),
    ('Entropi: ', 'Tırnak içindeki 20–256 karakterlik, boşluksuz dizelerde Shannon entropisi '
     'H = −Σ p(c)·log₂ p(c) hesaplanır; H ≥ 4,0 ise aday olur. Rastgele görünen anahtarları adı ne olursa olsun yakalar, '
     'ancak hash, kimlik ve kodlanmış veri de bu eşiği aşabilir.'),
    ('Filtre: ', 'Açık yer tutucular (${VAR}, <YOUR_KEY>, your_password), true/false gibi değerler, ad/tür/yol alanları, '
                 'bağımlılık sürümleri; entropi adaylarında 100 karakterlik önekte sır bağlamı şartı. v0.5 ile OID/şablon '
                 'değerleri, kendi adını taşıyan sabitler, yerelleştirme katalogları, hata kodu tabloları, belge cümleleri, '
                 'Go struct tag\'leri, Java anotasyonları ve üçlü operatörler. "password" gibi zayıf parolalar '
                 'bilinçli olarak elenmez; bunlar da gerçek bir sızıntı olabilir.'),
])
para('Üç mod bu adımların birleşimidir: regex; regex + entropi; regex + entropi + filtre ("filtreli"). Her bulgu '
     'dosya, başlangıç/bitiş satırı, sütun, tetikleyen yöntemler ve Türkçe açıklama içerir; değer alanı her zaman '
     '"[REDACTED]" olur. Bulgu nesnesi ham satırı veya değeri hiç saklamaz; bu yüzden JSON/CSV dışa aktarımları da '
     'geri çevrilebilir bilgi içermez. CSV\'de dosya adlarının hesap tablosu formülü olarak yorumlanmasını önlemek '
     'için =, +, -, @ ile başlayan hücrelere kaçış eklenir. Tarama tamamen çevrimdışıdır.')
para('Arayüzün dört ekranı vardır: klasör tarama (yöntem seçimi, dosyaya göre filtreleme, atlanan dosyalar, maskeli '
     'JSON/CSV indirme), araç karşılaştırması (kaydedilmiş ve kaynağı hash ile doğrulanan ölçümler), AI kodu deneyi ve '
     'yöntem açıklaması. Ayrılmış değerlendirme repolarını içeren yollar arayüzde taranamaz; böylece test verisi '
     'yanlışlıkla görülmez.')

doc.add_heading('4. Veri ve değerlendirme protokolü', 1)
para('Veri: Samsung CredData, yerel kopya revizyonu 01e3d135 (337 repo meta dosyası). Her satır aralığı T (gerçek '
     'kimlik bilgisi), F (değil) veya X (belirsiz) olarak etiketlidir. Proje kodu veri setindeki hiçbir kodu çalıştırmaz.')
para('Bölümler: Her yeni motor sürümü için, o ana kadar görülen tüm repolar dışlanarak repo kimliklerinin SHA-256 '
     'sırasındaki sonraki 10 repo, tarama yapılmadan seçildi; skora göre değiştirme yapılmadı. v0.2 için 10+10, '
     'v0.3 için 10, v0.4 için 10 repo kullanıldı. Final için bu 40 reponun tamamı geliştirme verisi ilan edildi '
     f'({DEV["versions"]["0.4.0"]["scanned_files"] + len(DEV["versions"]["0.4.0"]["skipped_files"])} dosya; '
     f'{len(DEV["versions"]["0.4.0"]["skipped_files"])}\'ü 1 MB sınırı nedeniyle atlanır) ve 10 yeni repo ({R["input_files"]} dosya) final test olarak '
     'motor değişikliğinden önce ayrıldı. 40 reponun tüm dosyalarına göre birebir kopya denetimi yapıldı (0 kopya); '
     'eksik dosyalı repo çıkmadı. Yakın kopya denetimi yapılmadı.')
para('Dondurma: Final testten önce motor, skorlama, karşılaştırma ve çalıştırıcı kodu, iki harici aracın '
     'çalıştırılabilir dosyaları ve manifest SHA-256 ile kaydedildi (experiments/final_freeze.json); motorun kopyası '
     'experiments/frozen_v0_5_scanner.py olarak saklandı. Çalıştırıcı, sonuç dosyası varsa veya dondurulan bir dosya '
     'değiştiyse çalışmayı reddeder. Test bir kez çalıştırıldı ve ardından kural değiştirilmedi.')
para('Araçlar: Gitleaks 8.30.1 (dir modu, varsayılan kurallar, --redact) ve detect-secrets 1.5.0 (--all-files, '
     '--no-verify) aynı dosyaların geçici kopyası üzerinde çalıştırıldı. Araç çıktılarından yalnız dosya/satır/kural '
     'saklandı.')
para('Ölçüm birimi: benzersiz etiketli dosya/satır. Yalnız T ve F satırları puanlanır; X ve çelişkili satırlar hariç '
     'tutulur, etiketsiz satırlardaki bulgular ayrıca sayılır ve otomatik yanlış alarm kabul edilmez. Atlanan dosyaların '
     'etiketleri paydada kalır (T ise FN). Uzun PEM blokları çok sayıda satır olarak sonucu baskılayabildiği için PEM '
     'blokları tek birim olarak ayrı, diğer satırlar "PEM dışı" görünümde raporlanır. Bu, kimlik bilgisi düzeyinde değil '
     'satır düzeyinde bir ölçümdür.')

doc.add_heading('5. Sonuçlar', 1)
doc.add_heading('5.1 Final bağımsız test (v0.5)', 2)
para(f'Final testte {R["input_files"]} dosyanın tamamı okundu (atlanan 0). Etiket kayıtları: T '
     f'{R["label_summary"]["T"]}, F {R["label_summary"]["F"]}, X {R["label_summary"]["X"]}; '
     f'{R["supplementary_views"]["0.5.0 filtered"]["pem_annotation_blocks"]} PEM bloğu. Tablo 1 ana görünümü, Şekil 2 '
     'seçili yöntemleri gösterir.')
rows = [metric_row(f'v{v[0]}.{v[2]} {label}', view(f'{v} {mode}')) for v in ['0.4.0', '0.5.0']
        for mode, label in [('regex', 'regex'), ('regex_entropy', 'regex+entropi'), ('filtered', 'filtreli')]]
rows += [metric_row('Gitleaks 8.30.1', g), metric_row('detect-secrets 1.5.0', ds)]
table(['Yöntem', 'TP', 'FP', 'FN', 'Precision %', 'Recall %', 'F1 %'], rows, [4.6, 1.3, 1.3, 1.3, 2.2, 2.0, 1.8],
      'Tablo 1. Final test, PEM dışı etiketli satırlar (aynı 657 dosya, tek çalıştırma).', bold_rows=(5,))
figure(OUT / 'fig_final_results.png', 15.5, 'Şekil 2. Final testte PEM dışı satırlarda precision, recall ve F1.')
allm = lambda m: m
rows = [metric_row('v0.5 filtreli', R['secretguard']['modes']['filtered']),
        metric_row('v0.5 regex+entropi', R['secretguard']['modes']['regex_entropy']),
        metric_row('Gitleaks', R['external_tools']['gitleaks']['metrics']),
        metric_row('detect-secrets', R['external_tools']['detect-secrets']['metrics'])]
pb = lambda k: view(k, 'pem_blocks')
table(['Tüm etiketli satırlar', 'TP', 'FP', 'FN', 'Precision %', 'Recall %', 'F1 %'], rows, [4.6, 1.3, 1.3, 1.3, 2.2, 2.0, 1.8],
      f'Tablo 2. Aynı test, PEM satırları dahil. PEM blokları (29 T blok): v0.5 filtreli {pb("0.5.0 filtered")["tp"]}, '
      f'Gitleaks {pb("gitleaks")["tp"]}, detect-secrets {pb("detect-secrets")["tp"]} bloğu buldu.')
para('Yorum: SecretGuard yüksek recall ile çalışıyor; filtreli mod PEM dışı T satırlarının %'
     f'{pct(f5["recall_labeled"])}\'ini buldu. Asıl zayıflık precision: {f5["fp"]} F etiketli satır işaretlendi. '
     f'Gitleaks neredeyse hiç yanlış alarm vermedi ({g["fp"]} FP) fakat genel parola atamalarının çoğunu kaçırdı; '
     'PEM bloklarında ise en iyi araç oldu. detect-secrets ikisinin arasında kaldı. Filtrenin bedeli de görülüyor: '
     f'regex+entropi recall\'u %{pct(re5["recall_labeled"])}\'e çıkarıyor ama {re5["fp"] - f5["fp"]} yanlış alarm ve '
     f'{R["secretguard"]["modes"]["regex_entropy"]["unlabeled_predicted_lines"]} etiketsiz satır ekliyor. Bu sonuç, '
     '"tek doğru araç" yerine kullanım amacına göre farklı dengeler olduğunu gösteriyor.')

doc.add_heading('5.2 Aynı girdide sürüm karşılaştırması ve tarihçe', 2)
para(f'v0.4 ve v0.5 aynı 657 dosyada çalıştırıldı. Filtreli modda PEM dışı TP {f4["tp"]}→{f5["tp"]}, FP '
     f'{f4["fp"]}→{f5["fp"]}, FN {f4["fn"]}→{f5["fn"]}; F1 %{pct(f4["f1_labeled"])}→%{pct(f5["f1_labeled"])}. Üç modun '
     'hepsinde F1 arttı. Kazanç küçüktür; geliştirme verisindeki iyileşme çok daha büyüktü (Bölüm 6). Tablo 3 önceki '
     'dondurulmuş testleri gösterir. Satırlar farklı veri bölümlerine aittir ve birbirleriyle sürüm gelişimi olarak '
     'karşılaştırılamaz; anlamlı karşılaştırma yalnız aynı satırdaki araçlar arasındadır.')
v3 = lambda k: V3['supplementary_views'][k]['non_pem_lines']
v4 = lambda k: V4['supplementary_views'][k]['non_pem_lines']
f1 = lambda m: pct(m['f1_labeled'])
table(['Test bölümü (dosya)', 'Kendi sürümü filtreli F1 %', 'Önceki sürüm, aynı girdi', 'Gitleaks F1 %', 'detect-secrets F1 %'], [
    ['v0.2 testi (248), tüm satırlar', pct(V2['secretguard']['modes']['filtered']['f1_labeled']), '–',
     pct(V2['external_tools']['gitleaks']['metrics']['f1_labeled']), pct(V2['external_tools']['detect-secrets']['metrics']['f1_labeled'])],
    ['v0.3 testi (736), PEM dışı', f1(v3('0.3.0 filtered')), f1(v3('0.2.0 filtered')) + ' (v0.2)', f1(v3('gitleaks')), f1(v3('detect-secrets'))],
    ['v0.4 testi (172), PEM dışı', f1(v4('0.4.0 filtered')), f1(v4('0.3.0 filtered')) + ' (v0.3)', f1(v4('gitleaks')), f1(v4('detect-secrets'))],
    ['Final v0.5 testi (657), PEM dışı', f1(f5), f1(f4) + ' (v0.4)', f1(g), f1(ds)],
], [5.0, 3.0, 3.0, 2.4, 2.6], 'Tablo 3. Her sürümün kendi ayrılmış testi. v0.3 bölümünde Gitleaks açıkça üstündü; '
   'SecretGuard o bölümdeki kripto test vektörlerinin çoğunu kaçırmıştı.')

doc.add_heading('6. Hata analizi ve final iyileştirmeler', 1)
para('v0.5 değişiklikleri yalnız 40 geliştirme reposunda yapıldı. Hata satırları maskeli biçimde incelendi: etiketli '
     'değer aralığı, tırnak içerikleri ve uzun token\'lar gizlenerek yalnız satırın sözdizimi görüldü; ham CredData '
     'değeri yazdırılmadı. Hatalar dosya türü, etiket kategorisi ve tetikleyen kurala göre gruplandı. Her değişiklik '
     'tek tek kapatılarak (ablation) TP kaybı ve FP etkisi ölçüldü; bir genel kural ancak geliştirme verisinde gerçek '
     'sırları kaybettirmiyorsa tutuldu. Her kural için hem gerçek sabit hem zararsız benzer içeren birim testleri '
     'yazıldı (tests/test_formats_v05.py).')
d4, d5 = DEV['versions']['0.4.0']['modes']['filtered'], DEV['versions']['0.5.0']['modes']['filtered']
table(['Değişiklik (geliştirme, filtreli, PEM dışı)', 'TP etkisi', 'FP etkisi'], [
    ['OpenSSL hexkey:/hexsalt: seçenekleri', '+50', '0'],
    ['Kripto test vektörü adları (Salt, Ctrl.hexkey) ve geniş bağlam', '+19', '0'],
    ['camelCase/snake ad ayrıştırma (proxyPass, authCode)', '+8', '+12'],
    ['Filtre: yerelleştirme katalogları (.strings, .po, .resx)', '0', '−33'],
    ['Filtre: kendi adını taşıyan sabitler', '0', '−19'],
    ['Filtre: OID/şablon, hata tabloları, belge cümleleri, Go tag, anotasyon, üçlü operatör', '0', '−3 … −9 (her biri)'],
    ['Denenip çıkarılan: setPassword("…") setter kuralı / C bayt dizisi', '+2 / 0', '+6 / +1'],
], [10.0, 2.5, 3.5], 'Tablo 4. Geliştirme verisinde marjinal etkiler (her biri ilgili ölçüm anında tek başına kapatılarak). '
   'Toplam: PEM dışı TP 4844→4929, FP 602→506, FN 326→241.')
dv = lambda v, m: DEV['versions'][v]['modes'][m]
table(['Geliştirme (40 repo), tüm satırlar', 'TP', 'FP', 'FN', 'Precision %', 'Recall %', 'F1 %'],
      [metric_row(f'v{v[:3]} {lab}', dv(v, m)) for v in ['0.4.0', '0.5.0'] for m, lab in [('regex', 'regex'), ('regex_entropy', 'regex+entropi'), ('filtered', 'filtreli')]],
      [4.6, 1.3, 1.3, 1.3, 2.2, 2.0, 1.8],
      'Tablo 5. Geliştirme verisi (bağımsız sonuç değildir). Çok sayıda PEM ve kripto test vektörü satırı bu değerleri '
      'yükseltir; bu yüzden final testle doğrudan karşılaştırılmamalıdır.')
para(f'Tüm satırlar dahil geliştirme sonucu filtreli F1 %{pct(d4["f1_labeled"])}→%{pct(d5["f1_labeled"])} oldu. '
     'Final testteki çok daha küçük kazanç, geliştirme verisinde düzeltilen kalıpların (ör. belirli OpenSSL test '
     'dosyaları) yeni repolarda daha seyrek olduğunu gösteriyor. Ayrı test bölümü olmasaydı iyileştirme olduğundan '
     'büyük görünecekti.')
para('Kalan hata türleri (geliştirme verisinden maskeli örnekler):', bold_prefix=None)
bullets([
    ('Test verisi yanlış alarmları: ', 'Go tablo testlerinde {name: "...", secret: "[REDACTED]"} gibi sabitler F '
     'etiketli. Sözdizimi test verisini gerçek yapılandırmadan ayıramıyor; test klasörlerini topluca dışlamak ise '
     'gerçek sızıntıları kaçırtır, bu yüzden yapılmadı.'),
    ('Kimlik benzeri değerler: ', 'CredData bazı GUID\'leri ve kimlikleri T etiketliyor (SubjectId = "[REDACTED-GUID]"). '
     'Sır kelimesi ve yüksek entropi olmadığından hiçbir kural tetiklenmiyor.'),
    ('URL test girdileri: ', 'C# testlerindeki InlineData("scheme://user:pass@host") satırları F etiketli; URL '
     'parolası kuralı bunları işaretliyor.'),
    ('Kripto test vektörleri: ', 'Aynı biçimdeki "Key = <hex>" satırları bazı dosyalarda T, bazılarında F '
     'etiketli; satır biçiminden ayrılamıyor.'),
])

doc.add_heading('7. AI tarafından üretilen kod deneyi', 1)
aisum = lambda k: AI['tools'][k]['summary']
para('Groq üzerinden ücretsiz openai/gpt-oss-20b modeline beş geliştirme görevi (veritabanı bağlantısı, API '
     'istemcisi, JWT servisi, bulut yükleme, CI yayınlama) her biri üç ayrı istekle verildi; 15 Python çıktısı '
     'alındı (17 Kasım). İstemler sır yazılmasını istemiyordu ve üretilen kodlar çalıştırılmadı. API anahtarı kayıtlara '
     'girmedi. Etiketler, tarayıcı sonuçları görülmeden asistan tarafından statik inceleme ile hazırlandı ve '
     'donduruldu; bağımsız insan etiketlemesi değildir.')
para('Bulgular: 4 dosyada toplam 5 satırda koda yazılmış örnek kimlik bilgisi adayı, 7 satırda yer tutucu, 9 dosyada '
     '12 ortam değişkeni/dış kaynak referansı vardı (kategoriler örtüşebilir). Gerçek bir hesaba ait sızıntı kanıtı '
     'yoktur; 4/15 bu küçük örneklemin sayısıdır, modelin genel güvenlik oranı değildir. Üç JWT örneğinde yer tutucu '
     'biçimli imzalama anahtarı doğrudan kullanılıyordu; "yer tutucu" etiketi güvenli kullanım anlamına gelmez.')
table(['Araç (aynı 15 dosya)', 'Sabit aday satırı (5)', 'Pozitif dosya (4)', 'Yer tutucu satırı uyarısı (7)'], [
    ['SecretGuard v0.5 filtreli', aisum('SecretGuard filtered')['hardcoded_candidate']['detected_lines'],
     aisum('SecretGuard filtered')['hardcoded_sample_coverage']['detected_samples'], aisum('SecretGuard filtered')['placeholder']['detected_lines']],
    ['Gitleaks 8.30.1', aisum('gitleaks')['hardcoded_candidate']['detected_lines'], aisum('gitleaks')['hardcoded_sample_coverage']['detected_samples'], aisum('gitleaks')['placeholder']['detected_lines']],
    ['detect-secrets 1.5.0', aisum('detect-secrets')['hardcoded_candidate']['detected_lines'], aisum('detect-secrets')['hardcoded_sample_coverage']['detected_samples'], aisum('detect-secrets')['placeholder']['detected_lines']],
], [6.0, 3.4, 3.0, 4.0], 'Tablo 6. AI çıktıları. v0.2 bu 5 satırın yalnız 1\'ini buluyordu; Python sözlük desteği '
   'bu örnekler görüldükten sonra eklendiği için v0.3–v0.5\'in 5/5 sonucu bağımsız bir test değil, yeniden ölçümdür. '
   'Diğer satırlar eksiksiz negatif etiketlenmediğinden precision/F1 hesaplanmadı.')

doc.add_heading('8. Doğrulama: testler ve arayüz', 1)
para('65 otomatik test (14 modül) 29 Kasım 2026\'da geçti: motor kuralları ve filtreler, ölçüm/skorlama, araç çıktısı '
     'normalizasyonu, sonuçların üzerine yazılmasını ve değişmiş dosyayla ölçümü engelleyen korumalar, demo klasörlerinin '
     'sabit beklentileri ve Streamlit AppTest ile tarama, hata ve sayfa geçişi akışı. Arayüz ayrıca gerçek tarayıcıda '
     'kontrol edildi: demo taraması, geçersiz klasör, ayrılmış test klasörünün engellenmesi, boş sonuç ve binary dosya '
     'atlaması; JSON ve CSV indirmelerinin gerçek içeriğinde yalnız "[REDACTED]" bulunduğu ve sahte ham değerlerin '
     'geçmediği doğrulandı (results/ui_checks/final_check.json).')
figure(ROOT / 'results/ui_checks/final_scan_demo_methods.jpg', 11.5,
       'Şekil 3. Yöntem demosu klasörünün filtreli taraması: 4 dosya, 3 maskeli bulgu (regex 8, regex+entropi 9).')
figure(ROOT / 'results/ui_checks/final_comparison_chart.jpg', 11.5,
       'Şekil 4. Araç karşılaştırması ekranı: final bölümün kayıtlı ve hash ile doğrulanan sonuçları.')

doc.add_heading('9. Aracın kendi güvenliği, etik ve yeniden üretim', 1)
para('Bir sır tarayıcısı, bulduğu sırları başka bir yere sızdırırsa yeni bir risk oluşturur. Bu nedenle tasarımda şu '
     'önlemler alındı:')
bullets([
    ('Veri minimizasyonu: ', 'Bulgu nesnesi değer, satır metni veya geri çevrilebilir hash tutmaz; arayüz, JSON, CSV ve '
     'deney kayıtları yalnız konum ve kural adı içerir. Harici araçlar --redact ile çalıştırılır, çıktılarından yalnız '
     'dosya/satır/kural alınır; araçların hata mesajları kayda yazılmaz.'),
    ('Yerel çalışma: ', 'Arayüz yalnız 127.0.0.1 adresine bağlanır; tarama sırasında ağ çağrısı yoktur, anahtarlar '
     'çevrimiçi denenmez. Bu hem gizlilik hem de başkasına ait hesapları yetkisiz kullanmama gereğidir.'),
    ('Güvenilmeyen içerik: ', 'Veri setindeki ve AI tarafından üretilen kodlar hiçbir zaman çalıştırılmaz; Python '
     'desteği yalnız ast.parse ile statik çözümleme yapar. Sembolik bağlantılar izlenmez, meta dosyalarındaki yollar '
     'veri kökünün dışına çıkamaz.'),
    ('Ölçüm etiği: ', 'Test bölümleri skor görülmeden seçildi, sonuçlar kötü olduğunda da saklandı ve hiçbir eski kayıt '
     'üzerine yazılmadı. Hata incelemesinde ham değerler maskelendi.'),
])
t = R['secretguard']['modes']
para(f'Performans: Final testteki {R["input_files"]} dosya (~{R["input_bytes"] / 1e6:.1f} MB) aynı dizüstü bilgisayarda '
     f'SecretGuard ile mod başına {t["regex"]["seconds"]:.1f}–{t["filtered"]["seconds"]:.1f} s, Gitleaks ile '
     f'{R["external_tools"]["gitleaks"]["seconds"]:.1f} s, detect-secrets ile {R["external_tools"]["detect-secrets"]["seconds"]:.1f} s '
     'sürdü. Bu tek ölçümlük bir gözlemdir; hız karşılaştırması iddiası değildir.')
para('Yeniden üretim: Seçim, dondurma ve ölçüm adımları ayrı komutlardır: python -m secretguard.final_eval reserve | '
     'development | freeze | evaluate. Manifest; repo kimliklerini, meta dosyası ve her girdi dosyasının SHA-256 '
     'değerini içerir, bu yüzden veri değişirse ölçüm başlamaz. Önceki sürümler için ayrı çalıştırıcılar ve dondurulmuş '
     'motor kopyaları korunur; eski sonuçların yeni motorla yeniden üretilmesi engellenmiştir.')

doc.add_heading('10. Sınırlılıklar', 1)
bullets([
    'Final testte PEM dışı precision yaklaşık %59; yanlış alarmların önemli kısmı test verisi ve arayüz metinleri.',
    'Ölçüm satır düzeyindedir; aynı satırda yanlış değeri işaretleyen bulgu da TP sayılabilir.',
    'Etiketler CredData\'ya aittir; bazı biçimlerde (kripto test vektörleri, GUID) tutarsız görünür.',
    'Git geçmişi, sıkıştırılmış dosyalar ve 1 MB üzeri dosyalar taranmaz; yakın kopya denetimi yapılmadı.',
    'Kimlik bilgilerinin geçerliliği doğrulanmaz; bulgu çalışan bir anahtar olduğu anlamına gelmez.',
    'AI deneyi 15 çıktılık küçük bir örneklemdir ve etiketleri bağımsız insan incelemesinden geçmemiştir.',
])

doc.add_heading('11. Sonuç ve öğrenilenler', 1)
para('Proje önerisindeki tüm amaçlar gerçekleştirildi: yerel tarama, üç tespit yöntemi, yer tutucu ve bağlam '
     'filtreleri, maskeli bulgular gösteren arayüz ve dışa aktarımlar, yöntemlerin ölçümü. Geri bildirimle eklenen üç '
     'çalışma da tamamlandı. En önemli dersler:')
bullets([
    ('Geliştirme kazancı yeni veride küçülür. ', 'Aynı değişiklikler geliştirme verisinde FP\'yi %16 azaltırken '
     'yeni testte F1\'i yaklaşık bir puan artırdı. Kuralları önce dondurmak bu farkı görünür kıldı.'),
    ('Precision ve recall farklı ihtiyaçlardır. ', 'Gitleaks\'in az alarm üreten yaklaşımı CI engellemesi için, '
     'SecretGuard\'ın yüksek recall\'u ise yayımlama öncesi manuel inceleme için daha uygundur.'),
    ('Güvenli raporlama tasarım gereğidir. ', 'Bulgu nesnesinin ham değeri hiç tutmaması, maskelemenin sonradan '
     'unutulabilecek bir adım olmasını engelledi.'),
    ('Toplu dışlama cazip ama tehlikelidir. ', 'Test klasörlerini veya zayıf parolaları elemek skoru artırabilirdi; '
     'gerçek sızıntıları gizleyeceği için yapılmadı.'),
])
para('Gelecek çalışma: dosya/dizin bağlamıyla (test fixture, örnek dosya) olasılıksal puanlama, Git geçmişi taraması '
     've değer düzeyinde etiketlerle ölçüm.')

doc.add_heading('Kaynaklar', 1)
for ref in [
    'Samsung CredData: Credential Dataset. https://github.com/Samsung/CredData (yerel revizyon 01e3d135).',
    'Gitleaks 8.30.1. https://github.com/gitleaks/gitleaks',
    'Yelp detect-secrets 1.5.0. https://github.com/Yelp/detect-secrets',
    'C. E. Shannon, "A Mathematical Theory of Communication," Bell System Technical Journal, 27, 1948.',
    'M. Meli, M. R. McNiece, B. Reaves, "How Bad Can It Git? Characterizing Secret Leakage in Public GitHub Repositories," NDSS 2019.',
    'Streamlit 1.67. https://streamlit.io · Groq API, openai/gpt-oss-20b modeli (17 Kasım 2026 erişimi).',
]:
    p = doc.add_paragraph(ref, style='List Number'); p.paragraph_format.space_after = Pt(1)
    for r in p.runs: r.font.size = Pt(9.5)
para('Kod, testler, manifestler, dondurma kayıtları ve maskeli sonuç dosyaları https://github.com/SametBozdogan/secretguard '
     'deposundadır (CredData verisi depoya dahil değildir); yeniden üretim '
     'komutları README.md ve docs/FINAL_PROGRESS.md içinde verilmiştir.', size=9, italic=True)

target = OUT / 'SecretGuard_Final_Rapor.docx'
doc.save(target)
print('Wrote', target)
