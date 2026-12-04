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
    'Bu projede, bir klasördeki kaynak kodda unutulmuş parola, API anahtarı ve token gibi kimlik bilgilerini bulan '
    'SecretGuard adlı bir Python aracı geliştirdim. Araç regex kuralları, Shannon entropisi ve bağlam filtreleri '
    'kullanıyor; bulduğu değeri hiçbir çıktıda göstermiyor. Aracı Samsung CredData etiketli verisiyle ölçtüm. Her '
    'sürümde kuralları önce sabitledim, sonra daha önce hiç bakmadığım yeni repolarda tek bir ölçüm yaptım. Final '
    f'sürüm v0.5, 10 yeni repodaki {R["input_files"]} dosyada (PEM dışı satırlar) %{pct(f5["precision_labeled"])} '
    f'precision, %{pct(f5["recall_labeled"])} recall ve %{pct(f5["f1_labeled"])} F1 aldı. Aynı dosyalarda Gitleaks '
    f'çok az yanlış alarm verdi (%{pct(g["precision_labeled"])} precision) ama sırların büyük kısmını kaçırdı '
    f'(%{pct(g["recall_labeled"])} recall); detect-secrets %{pct(ds["f1_labeled"])} F1 aldı. v0.5, aynı dosyalarda '
    f'v0.4\'ten biraz daha iyi çıktı ({f5["tp"] - f4["tp"]:+d} TP, {f5["fp"] - f4["fp"]:+d} FP). Ek olarak ücretsiz '
    'bir LLM\'e yazdırdığım 15 Python dosyasının 4\'ünde koda gömülü örnek kimlik bilgisi buldum.')

doc.add_heading('1. Problem, amaç ve kapsam', 1)
para('Yazılımcılar bazen işi hızlandırmak için parola veya API anahtarını doğrudan koda ya da yapılandırma dosyasına '
     'yazar. Kod GitHub\'a yüklendiğinde veya paylaşıldığında bu değer de onunla birlikte gider. Sonradan silinse bile '
     'eski kopyalarda kalır. Bir veritabanı parolası ya da bulut anahtarı, başkasının sisteme girmesi için yeterli '
     'olabilir. Proje önerisinde hedef kullanıcıyı, kodunu yayımlamadan önce kontrol etmek isteyen öğrenciler ve küçük '
     'ekipler olarak belirlemiştim.')
para('Onaylanan önerideki amaçlar şunlardı: (1) seçilen yerel klasördeki dosyaları taramak, (2) olası parola, API '
     'anahtarı ve token\'ları bulmak, (3) regex ve entropi analizini kullanmak, (4) yer tutucuları eleyerek yanlış '
     'alarmı azaltmak, (5) bulguları dosya, satır, yöntem ve açıklamayla basit bir arayüzde maskeli göstermek, (6) üç '
     'yöntemin doğruluğunu ölçmek. Ara değerlendirmeden sonra hocamın önerisiyle üç çalışma daha ekledim: gerçek '
     'etiketli veriyle (CredData) test, aynı dosyalarda Gitleaks ve detect-secrets ile karşılaştırma ve bir LLM\'in '
     'yazdığı kodun incelenmesi.')
para('Git geçmişini taramak, bulunan anahtarın gerçekten çalışıp çalışmadığını denemek, buluta yükleme ve LLM ile '
     'tespit yapmak kapsam dışında kaldı. Hedefim ticari araçları geçmek değil; çalışan, nasıl çalıştığını '
     'açıklayabildiğim ve dürüstçe ölçtüğüm bir prototip yapmaktı.')

doc.add_heading('2. İlgili araçlar ve yaklaşımlar', 1)
para('Bu alanda iki yaygın yaklaşım var. Gitleaks gibi kalıp tabanlı araçlar, AWS anahtarı, GitHub token\'ı veya özel '
     'anahtar bloğu gibi bilinen biçimleri düzenli ifadelerle arar. Bu yöntem bilinen biçimlerde çok az yanlış alarm '
     'verir, ama "db_password = ..." gibi sıradan parolaları kolayca kaçırabilir. Yelp\'in detect-secrets aracı ise '
     'anahtar kelimeleri, yüksek entropili dizeleri ve sağlayıcıya özel eklentileri birleştirip sonuçları sezgisel '
     'filtrelerle azaltır. Meli ve arkadaşlarının GitHub üzerine yaptığı çalışma, herkese açık depolarda sızan '
     'anahtarların yaygın olduğunu ve yüklendikten kısa süre sonra bulunabildiğini gösteriyor. Bu yüzden sızıntıyı '
     'kod yayımlanmadan önce yakalamak önemli. Samsung CredData ise bu tür araçları karşılaştırmak için hazırlanmış, '
     'satır aralığı düzeyinde T/F/X olarak etiketlenmiş bir veri seti.')
para('SecretGuard\'da bu iki yaklaşımı küçük ölçekte birleştirdim: anahtar kelimeli atama ve biçim kuralları, isteğe '
     'bağlı entropi kontrolü ve açıklanabilir filtreler. Her bulguda hangi kuralın neden tetiklendiğini göstermek ve '
     'aynı veride hangi yaklaşımın ne tür hata yaptığını ölçebilmek istedim.')

doc.add_heading('3. Tasarım ve uygulama', 1)
para('Aracı Python 3.11 ile yazdım. Tespit motoru (secretguard/scanner.py) hem komut satırından hem de yerel bir '
     'Streamlit arayüzünden kullanılabiliyor. Şekil 1 genel akışı gösteriyor:')
figure(OUT / 'fig_architecture.png', 15.0, 'Şekil 1. SecretGuard akışı; alt çizgiler üç modun hangi adımları kullandığını gösterir.')
bullets([
    ('Okuma: ', 'Klasör gezilirken sembolik bağlantılar izlenmiyor; .git, .venv ve node_modules gibi dizinler '
                'atlanıyor. UTF-8 metin dosyaları okunuyor. 1 MB\'tan büyük, binary veya okunamayan dosyalar atlanıyor, '
                'ama nedeniyle birlikte raporlanıyor. Test klasörlerini toptan dışarıda bırakmadım.'),
    ('Kurallar (regex): ', 'password, secret, token, api_key gibi adlara yapılan atamalar (v0.5\'te proxyPass gibi '
     'camelCase adlar da), tırnaksız yapılandırma satırları, URL içindeki kullanıcı:parola, SQL ve OpenSSL parola '
     'parametreleri, Basic/Bearer başlıkları, JWT, AWS ve GitHub token biçimleri, PEM özel anahtar blokları ve kripto '
     'bağlamındaki onaltılık anahtarlar. Python dosyalarında parola sözlükleri, kod çalıştırılmadan AST ile okunuyor.'),
    ('Entropi: ', 'Tırnak içindeki 20–256 karakterlik, boşluksuz dizeler için Shannon entropisi '
     'H = −Σ p(c)·log₂ p(c) hesaplanıyor; H ≥ 4,0 ise dize aday oluyor. Böylece adı ne olursa olsun rastgele görünen '
     'anahtarlar yakalanıyor. Ancak hash, kimlik numarası ve kodlanmış veri de bu eşiği geçebiliyor.'),
    ('Filtre: ', '${VAR}, <YOUR_KEY>, your_password gibi yer tutucular, true/false değerleri, ad/tür/yol alanları ve '
                 'bağımlılık sürümleri eleniyor. Entropi adayı için yakınında sır kelimesi geçmesi gerekiyor. v0.5\'te '
                 'OID ve şablon değerleri, kendi adını taşıyan sabitler, çeviri dosyaları, hata kodu tabloları, açıklama '
                 'cümleleri, Go struct tag\'leri, Java anotasyonları ve üçlü operatörler için de filtre ekledim. '
                 '"password" gibi zayıf parolaları ise bilerek elemedim, çünkü bunlar da gerçek bir sızıntı olabilir.'),
])
para('Üç mod bu adımların birleşimi: sadece regex, regex + entropi ve hepsine filtrenin eklendiği "filtreli" mod. '
     'Her bulguda dosya, satır, sütun, tetikleyen yöntem ve Türkçe bir açıklama var; değer alanında ise her zaman '
     '"[REDACTED]" yazıyor. Bulgu kaydı ham satırı veya değeri hiç tutmadığı için JSON ve CSV dışa aktarımlarından da '
     'değer geri elde edilemiyor. CSV\'de =, +, -, @ ile başlayan hücreler, Excel\'in onları formül sanmaması için '
     'kaçışlanıyor. Tarama tamamen çevrimdışı.')
para('Arayüzde dört ekran var: klasör tarama (yöntem seçme, dosyaya göre süzme, atlanan dosyalar, maskeli JSON/CSV '
     'indirme), araç karşılaştırması, AI kodu deneyi ve yöntem açıklaması. Karşılaştırma ekranı kayıtlı sonuçları '
     'gösteriyor ve kaynaklarını hash ile kontrol ediyor. Test için ayrılmış repoların yolları arayüzden taranamıyor; '
     'böylece test verisini yanlışlıkla açmamış oluyorum.')

doc.add_heading('4. Veri ve değerlendirme yöntemi', 1)
para('Veri olarak Samsung CredData\'nın yerel kopyasını (revizyon 01e3d135, 337 repo) kullandım. Veri setinde her '
     'şüpheli satır aralığı T (gerçek kimlik bilgisi), F (değil) veya X (belirsiz) olarak etiketli. Veri setindeki '
     'hiçbir kodu çalıştırmadım.')
para('Ölçümde en çok dikkat ettiğim şey, test verisine bakarak kuralları ayarlamamaktı. Bu yüzden her yeni sürüm '
     'için, o ana kadar baktığım tüm repoları dışarıda bırakıp repo kimliklerinin SHA-256 sırasına göre sıradaki 10 '
     'repoyu taramadan önce seçtim; skora göre değişiklik yapmadım. v0.2\'de 10+10, v0.3 ve v0.4\'te 10\'ar repo '
     'kullandım. Final için daha önce görülen 40 reponun tamamını geliştirme verisi yaptım '
     f'({DEV["versions"]["0.4.0"]["scanned_files"] + len(DEV["versions"]["0.4.0"]["skipped_files"])} dosya; '
     f'{len(DEV["versions"]["0.4.0"]["skipped_files"])} tanesi 1 MB sınırı yüzünden atlanıyor) ve motoru değiştirmeden '
     f'önce 10 yeni repoyu ({R["input_files"]} dosya) final test olarak ayırdım. Test dosyalarının geliştirme '
     'dosyalarıyla birebir aynısı olmadığını kontrol ettim (0 kopya). Benzer ama birebir aynı olmayan dosyaları '
     'kontrol etmedim.')
para('Final testten önce motoru, ölçüm kodunu, iki harici aracın dosyalarını ve test listesini SHA-256 ile kaydettim '
     '(experiments/final_freeze.json) ve motorun bir kopyasını sakladım (experiments/frozen_v0_5_scanner.py). Ölçüm '
     'programı, sonuç dosyası zaten varsa veya kaydedilen dosyalardan biri değiştiyse çalışmayı reddediyor. Testi bir '
     'kez çalıştırdım ve sonrasında kural değiştirmedim.')
para('Gitleaks 8.30.1\'i (dir modu, varsayılan kurallar, --redact) ve detect-secrets 1.5.0\'ı (--all-files, '
     '--no-verify) aynı dosyaların geçici bir kopyası üzerinde çalıştırdım. Çıktılarından yalnızca dosya, satır ve '
     'kural adını sakladım.')
para('Ölçüm birimi, etiketli bir dosya/satır çifti. Yalnızca T ve F satırlarını puanladım; X ve çelişkili etiketli '
     'satırları dışarıda bıraktım. Etiketsiz satırlardaki bulguları ayrıca saydım ve otomatik olarak yanlış alarm '
     'kabul etmedim. Atlanan dosyalardaki T satırları kaçırılmış (FN) sayılıyor. Bir PEM anahtarı onlarca satır '
     'sürdüğü için satır sayımını çarpıtabiliyor; bu yüzden PEM bloklarını ayrıca blok olarak saydım ve ana sonuçları '
     '"PEM dışı satırlar" üzerinden verdim. Bu ölçüm, kimlik bilgisi düzeyinde değil satır düzeyinde.')

doc.add_heading('5. Sonuçlar', 1)
doc.add_heading('5.1 Final test (v0.5)', 2)
para(f'Final testte {R["input_files"]} dosyanın hepsi okundu, atlanan dosya olmadı. Etiket sayıları: T '
     f'{R["label_summary"]["T"]}, F {R["label_summary"]["F"]}, X {R["label_summary"]["X"]}; ayrıca '
     f'{R["supplementary_views"]["0.5.0 filtered"]["pem_annotation_blocks"]} PEM bloğu var. Tablo 1 ana sonuçları, '
     'Şekil 2 seçilen yöntemleri gösteriyor.')
rows = [metric_row(f'v{v[0]}.{v[2]} {label}', view(f'{v} {mode}')) for v in ['0.4.0', '0.5.0']
        for mode, label in [('regex', 'regex'), ('regex_entropy', 'regex+entropi'), ('filtered', 'filtreli')]]
rows += [metric_row('Gitleaks 8.30.1', g), metric_row('detect-secrets 1.5.0', ds)]
table(['Yöntem', 'TP', 'FP', 'FN', 'Precision %', 'Recall %', 'F1 %'], rows, [4.6, 1.3, 1.3, 1.3, 2.2, 2.0, 1.8],
      'Tablo 1. Final test, PEM dışı etiketli satırlar (aynı 657 dosya, tek çalıştırma).', bold_rows=(5,))
figure(OUT / 'fig_final_results.png', 15.5, 'Şekil 2. Final testte PEM dışı satırlarda precision, recall ve F1.')
rows = [metric_row('v0.5 filtreli', R['secretguard']['modes']['filtered']),
        metric_row('v0.5 regex+entropi', R['secretguard']['modes']['regex_entropy']),
        metric_row('Gitleaks', R['external_tools']['gitleaks']['metrics']),
        metric_row('detect-secrets', R['external_tools']['detect-secrets']['metrics'])]
pb = lambda k: view(k, 'pem_blocks')
table(['Tüm etiketli satırlar', 'TP', 'FP', 'FN', 'Precision %', 'Recall %', 'F1 %'], rows, [4.6, 1.3, 1.3, 1.3, 2.2, 2.0, 1.8],
      f'Tablo 2. Aynı test, PEM satırları dahil. PEM blokları (29 T blok): v0.5 filtreli {pb("0.5.0 filtered")["tp"]}, '
      f'Gitleaks {pb("gitleaks")["tp"]}, detect-secrets {pb("detect-secrets")["tp"]} bloğu buldu.')
para('SecretGuard\'ın güçlü yanı recall: filtreli mod PEM dışı gerçek sırların %'
     f'{pct(f5["recall_labeled"])}\'ini buldu. Zayıf yanı ise precision: {f5["fp"]} zararsız satırı da işaretledi. '
     f'Gitleaks neredeyse hiç yanlış alarm vermedi ({g["fp"]} FP), ama sıradan parola atamalarının çoğunu kaçırdı; PEM '
     'bloklarında ise en iyi araç oldu. detect-secrets ikisinin arasında kaldı. Filtrelerin bir bedeli de var: '
     f'regex+entropi recall\'u %{pct(re5["recall_labeled"])}\'e çıkarıyor ama {re5["fp"] - f5["fp"]} yanlış alarm ve '
     f'incelenmesi gereken {R["secretguard"]["modes"]["regex_entropy"]["unlabeled_predicted_lines"]} etiketsiz satır '
     'daha ekliyor. Bence buradan çıkan sonuç, tek bir "en iyi araç" olmadığı; aracın nerede kullanılacağına göre '
     'farklı bir denge seçmek gerekiyor.')

doc.add_heading('5.2 Aynı dosyalarda sürüm karşılaştırması ve önceki testler', 2)
para(f'v0.4 ve v0.5\'i aynı 657 dosyada çalıştırdım. Filtreli modda PEM dışı TP {f4["tp"]}→{f5["tp"]}, FP '
     f'{f4["fp"]}→{f5["fp"]}, FN {f4["fn"]}→{f5["fn"]} oldu; F1 %{pct(f4["f1_labeled"])}\'dan '
     f'%{pct(f5["f1_labeled"])}\'e çıktı. Üç modun hepsinde F1 arttı, ama artış küçük; geliştirme verisindeki '
     'iyileşme çok daha büyüktü (Bölüm 6). Tablo 3 önceki sürümlerin kendi testlerini gösteriyor. Her satır farklı bir '
     'veri bölümüne ait olduğu için satırlar birbiriyle karşılaştırılmamalı; anlamlı karşılaştırma yalnızca aynı '
     'satırdaki araçlar arasında.')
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
para('v0.5\'teki değişiklikleri yalnızca 40 geliştirme reposuna bakarak yaptım. Hatalı satırları maskeli olarak '
     'inceledim: değerleri, tırnak içlerini ve uzun token\'ları gizleyip sadece satırın yapısına baktım; ham CredData '
     'değerlerini hiç ekrana yazdırmadım. Hataları dosya türüne, etiket kategorisine ve tetikleyen kurala göre '
     'grupladım. Her değişikliği tek tek kapatıp açarak etkisini ölçtüm ve bir kuralı yalnızca geliştirme verisinde '
     'gerçek bir sırrı kaçırtmıyorsa tuttum. Her yeni kural için hem gerçek bir sır hem de ona benzeyen zararsız bir '
     'satır içeren birim testleri yazdım (tests/test_formats_v05.py).')
d4, d5 = DEV['versions']['0.4.0']['modes']['filtered'], DEV['versions']['0.5.0']['modes']['filtered']
table(['Değişiklik (geliştirme, filtreli, PEM dışı)', 'TP etkisi', 'FP etkisi'], [
    ['OpenSSL hexkey:/hexsalt: seçenekleri', '+50', '0'],
    ['Kripto test vektörü adları (Salt, Ctrl.hexkey) ve geniş bağlam', '+19', '0'],
    ['camelCase/snake ad ayrıştırma (proxyPass, authCode)', '+8', '+12'],
    ['Filtre: yerelleştirme katalogları (.strings, .po, .resx)', '0', '−33'],
    ['Filtre: kendi adını taşıyan sabitler', '0', '−19'],
    ['Filtre: OID/şablon, hata tabloları, belge cümleleri, Go tag, anotasyon, üçlü operatör', '0', '−3 … −9 (her biri)'],
    ['Denenip çıkarılan: setPassword("…") setter kuralı / C bayt dizisi', '+2 / 0', '+6 / +1'],
], [10.0, 2.5, 3.5], 'Tablo 4. Geliştirme verisinde her değişikliğin tek başına etkisi. '
   'Toplam: PEM dışı TP 4844→4929, FP 602→506, FN 326→241.')
dv = lambda v, m: DEV['versions'][v]['modes'][m]
table(['Geliştirme (40 repo), tüm satırlar', 'TP', 'FP', 'FN', 'Precision %', 'Recall %', 'F1 %'],
      [metric_row(f'v{v[:3]} {lab}', dv(v, m)) for v in ['0.4.0', '0.5.0'] for m, lab in [('regex', 'regex'), ('regex_entropy', 'regex+entropi'), ('filtered', 'filtreli')]],
      [4.6, 1.3, 1.3, 1.3, 2.2, 2.0, 1.8],
      'Tablo 5. Geliştirme verisi (bağımsız sonuç değildir). Çok sayıda PEM ve kripto test vektörü satırı bu değerleri '
      'yükseltir; bu yüzden final testle doğrudan karşılaştırılmamalıdır.')
para(f'Geliştirme verisinde, tüm satırlar dahil filtreli F1 %{pct(d4["f1_labeled"])}\'dan %{pct(d5["f1_labeled"])}\'e '
     'çıktı. Final testteki kazancın çok daha küçük olması, düzelttiğim kalıpların (örneğin belirli OpenSSL test '
     'dosyaları) yeni repolarda daha az görüldüğünü gösteriyor. Ayrı bir test bölümüm olmasaydı iyileşmeyi '
     'olduğundan çok daha büyük sanacaktım.')
para('Hâlâ çözemediğim hata türleri (geliştirme verisinden, maskeli):', bold_prefix=None)
bullets([
    ('Test verisindeki örnek değerler: ', 'Go tablo testlerindeki {name: "...", secret: "[REDACTED]"} gibi sabitler '
     'veri setinde F etiketli. Satırın yapısına bakarak bunu gerçek bir yapılandırmadan ayıramıyorum. Test '
     'klasörlerini toptan dışlamak gerçek sızıntıları da kaçırtacağı için bunu yapmadım.'),
    ('Kimlik benzeri değerler: ', 'CredData bazı GUID ve kimlikleri T etiketliyor (SubjectId = "[REDACTED-GUID]"). '
     'Yanında sır kelimesi olmadığı ve entropisi yüksek olmadığı için hiçbir kural tetiklenmiyor.'),
    ('URL test girdileri: ', 'C# testlerindeki InlineData("scheme://user:pass@host") satırları F etiketli, ama URL '
     'parolası kuralı bunları işaretliyor.'),
    ('Kripto test vektörleri: ', 'Aynı biçimdeki "Key = <hex>" satırları bazı dosyalarda T, bazılarında F etiketli; '
     'satırın biçiminden hangisi olduğu anlaşılamıyor.'),
])

doc.add_heading('7. LLM tarafından üretilen kod deneyi', 1)
aisum = lambda k: AI['tools'][k]['summary']
para('Groq üzerinden ücretsiz openai/gpt-oss-20b modeline beş geliştirme görevi verdim (veritabanı bağlantısı, API '
     'istemcisi, JWT servisi, bulut yükleme, CI yayınlama) ve her görevi üç kez istedim; toplam 15 Python dosyası '
     'aldım (17 Kasım). İstemlerde sır yazılmasını istemedim, üretilen kodları da hiç çalıştırmadım. API anahtarım '
     'hiçbir kayda girmedi. Etiketleri, tarayıcı sonuçlarına bakmadan önce yapay zekâ asistanıyla birlikte statik '
     'inceleme yaparak hazırladım ve sabitledim; bu yüzden bağımsız bir insan etiketlemesi sayılmaz.')
para('4 dosyada toplam 5 satırda koda yazılmış örnek bir kimlik bilgisi vardı. Ayrıca 7 satırda yer tutucu, 9 '
     'dosyada 12 ortam değişkeni veya dış kaynak referansı buldum (kategoriler örtüşebiliyor). Bunların gerçek bir '
     'hesaba ait olduğuna dair bir kanıt yok; 4/15 sadece bu küçük örneğin sonucu, modelin genel davranışı hakkında '
     'bir oran değil. Üç JWT örneğinde yer tutucuya benzeyen bir imzalama anahtarı doğrudan kullanılıyordu; yani '
     '"yer tutucu" olması kodun güvenli olduğu anlamına gelmiyor.')
table(['Araç (aynı 15 dosya)', 'Sabit aday satırı (5)', 'Pozitif dosya (4)', 'Yer tutucu satırı uyarısı (7)'], [
    ['SecretGuard v0.5 filtreli', aisum('SecretGuard filtered')['hardcoded_candidate']['detected_lines'],
     aisum('SecretGuard filtered')['hardcoded_sample_coverage']['detected_samples'], aisum('SecretGuard filtered')['placeholder']['detected_lines']],
    ['Gitleaks 8.30.1', aisum('gitleaks')['hardcoded_candidate']['detected_lines'], aisum('gitleaks')['hardcoded_sample_coverage']['detected_samples'], aisum('gitleaks')['placeholder']['detected_lines']],
    ['detect-secrets 1.5.0', aisum('detect-secrets')['hardcoded_candidate']['detected_lines'], aisum('detect-secrets')['hardcoded_sample_coverage']['detected_samples'], aisum('detect-secrets')['placeholder']['detected_lines']],
], [6.0, 3.4, 3.0, 4.0], 'Tablo 6. AI çıktıları. v0.2 bu 5 satırın yalnız 1\'ini buluyordu; Python sözlük desteği '
   'bu örnekler görüldükten sonra eklendiği için v0.3–v0.5\'in 5/5 sonucu bağımsız bir test değil, yeniden ölçümdür. '
   'Diğer satırlar eksiksiz negatif etiketlenmediğinden precision/F1 hesaplanmadı.')

doc.add_heading('8. Doğrulama: testler ve arayüz', 1)
para('Projede 65 otomatik test var ve hepsi 29 Kasım 2026\'da geçti. Testler tespit kurallarını ve filtreleri, '
     'skorlamayı, harici araç çıktılarının okunmasını, eski sonuçların üzerine yazılmasını engelleyen korumaları, demo '
     'klasörlerindeki beklenen sayıları ve Streamlit AppTest ile arayüz akışını kapsıyor. Arayüzü ayrıca gerçek bir '
     'tarayıcıda da denedim: demo taraması, geçersiz klasör, test klasörünün engellenmesi, boş sonuç ve binary dosya '
     'atlama. İndirilen JSON ve CSV dosyalarının içinde yalnızca "[REDACTED]" olduğunu ve sahte değerlerin hiçbirinin '
     'geçmediğini kontrol ettim (results/ui_checks/final_check.json).')
figure(ROOT / 'results/ui_checks/final_scan_demo_methods.jpg', 11.5,
       'Şekil 3. Yöntem demosu klasörünün filtreli taraması: 4 dosya, 3 maskeli bulgu (regex 8, regex+entropi 9).')
figure(ROOT / 'results/ui_checks/final_comparison_chart.jpg', 11.5,
       'Şekil 4. Araç karşılaştırması ekranı: final bölümün kayıtlı ve hash ile doğrulanan sonuçları.')

doc.add_heading('9. Aracın kendi güvenliği, etik ve yeniden üretilebilirlik', 1)
para('Sır arayan bir araç, bulduğu sırları başka bir yere sızdırırsa kendisi yeni bir risk olur. Bunu önlemek için '
     'şu kararları aldım:')
bullets([
    ('Gereğinden fazla veri tutmamak: ', 'Bulgu kaydında değer, satır metni veya geri çevrilebilir hash yok; arayüz, '
     'JSON, CSV ve deney kayıtlarında sadece konum ve kural adı var. Harici araçları --redact ile çalıştırdım ve '
     'çıktılarından yalnızca dosya/satır/kural bilgisini aldım.'),
    ('Yerel çalışmak: ', 'Arayüz sadece 127.0.0.1 adresinde açılıyor, tarama sırasında hiçbir ağ isteği yapılmıyor ve '
     'anahtarlar çevrimiçi denenmiyor. Bu hem gizlilik hem de başkasının hesabını izinsiz kullanmamak için gerekli.'),
    ('Güvenilmeyen kodu çalıştırmamak: ', 'Veri setindeki ve LLM\'in ürettiği kodları hiç çalıştırmadım; Python '
     'dosyaları yalnızca ast.parse ile okunuyor. Sembolik bağlantılar izlenmiyor ve veri dosyalarındaki yollar veri '
     'klasörünün dışına çıkamıyor.'),
    ('Dürüst ölçüm: ', 'Test bölümlerini skora bakmadan seçtim, kötü çıkan sonuçları da sakladım ve hiçbir eski kaydın '
     'üzerine yazmadım. Hata incelemesinde ham değerleri maskeledim.'),
])
t = R['secretguard']['modes']
para(f'Performans: Final testteki {R["input_files"]} dosya (~{R["input_bytes"] / 1e6:.1f} MB) aynı bilgisayarda '
     f'SecretGuard ile mod başına {t["regex"]["seconds"]:.1f}–{t["filtered"]["seconds"]:.1f} sn, Gitleaks ile '
     f'{R["external_tools"]["gitleaks"]["seconds"]:.1f} sn, detect-secrets ile {R["external_tools"]["detect-secrets"]["seconds"]:.1f} sn '
     'sürdü. Bu tek seferlik bir gözlem; hız karşılaştırması olarak alınmamalı.')
para('Yeniden üretim: Test seçimi, dondurma ve ölçüm ayrı komutlar (python -m secretguard.final_eval reserve | '
     'development | freeze | evaluate). Test listesinde repo kimlikleri ve her dosyanın SHA-256 değeri var; veri '
     'değişirse ölçüm başlamıyor. Önceki sürümlerin çalıştırıcıları ve motor kopyaları da saklanıyor ve eski '
     'sonuçların yeni motorla tekrar üretilmesi engelleniyor.')

doc.add_heading('10. Sınırlılıklar', 1)
bullets([
    'Final testte PEM dışı precision yaklaşık %59; yanlış alarmların büyük kısmı test verisi ve arayüz metinleri.',
    'Ölçüm satır düzeyinde; aynı satırda yanlış değeri işaretleyen bir bulgu da doğru sayılabilir.',
    'Etiketler CredData\'ya ait; bazı biçimlerde (kripto test vektörleri, GUID) tutarsız görünüyor.',
    'Git geçmişi, sıkıştırılmış dosyalar ve 1 MB\'tan büyük dosyalar taranmıyor; benzer dosya kontrolü yapılmadı.',
    'Bulunan kimlik bilgilerinin çalışıp çalışmadığı denenmiyor; bulgu, çalışan bir anahtar anlamına gelmiyor.',
    'LLM deneyi 15 dosyalık küçük bir örnek ve etiketleri bağımsız bir insan incelemesinden geçmedi.',
])

doc.add_heading('11. Sonuç ve öğrendiklerim', 1)
para('Proje önerisindeki amaçların hepsini gerçekleştirdim: yerel tarama, üç tespit yöntemi, yer tutucu ve bağlam '
     'filtreleri, maskeli bulgular gösteren arayüz ve dışa aktarımlar ve yöntemlerin ölçülmesi. Geri bildirimle '
     'eklenen üç çalışmayı da tamamladım. Bu projeden çıkardığım en önemli dersler:')
bullets([
    ('Geliştirme verisindeki iyileşme yeni veride küçülüyor. ', 'Aynı değişiklikler geliştirme verisinde yanlış '
     'alarmları %16 azaltırken yeni testte F1\'i yalnızca bir puan kadar artırdı. Kuralları önceden sabitlemeseydim '
     'bu farkı göremezdim.'),
    ('Precision ve recall farklı ihtiyaçlara hizmet ediyor. ', 'Gitleaks\'in az alarm veren yapısı, kodu otomatik '
     'olarak engelleyen CI kontrolleri için daha uygun. SecretGuard\'ın yüksek recall\'u ise yayımlamadan önce elle '
     'yapılan bir kontrol için daha uygun.'),
    ('Güvenli raporlama baştan tasarlanmalı. ', 'Bulgu kaydının değeri hiç tutmaması, maskelemenin sonradan '
     'unutulabilecek bir adım olmasını engelledi.'),
    ('Toplu dışlama cazip ama tehlikeli. ', 'Test klasörlerini veya zayıf parolaları elemek skoru yükseltebilirdi, '
     'ama gerçek sızıntıları gizleyeceği için yapmadım.'),
])
para('İleride yapılabilecekler: dosyanın test veya örnek dosyası olup olmadığını hesaba katan bir puanlama, Git '
     'geçmişi taraması ve değer düzeyinde etiketlerle ölçüm.')

doc.add_heading('Yapay zekâ kullanımı beyanı', 1)
para('Bu projede yapay zekâ destekli bir kodlama asistanından (Anthropic Claude) yararlandım. Asistan; kodun bir '
     'kısmının yazılması ve hatalarının ayıklanması, testlerin hazırlanması, maskeli hata incelemesi, LLM deneyindeki '
     'etiketlerin hazırlanması ile bu raporun ve sunumun düzenlenmesinde destek verdi. Proje konusu ve kapsamı, '
     'değerlendirme yöntemi, hangi değişikliklerin yapılacağına dair kararlar ve sonuçların yorumlanması bana aittir. '
     'Raporda verilen tüm sayılar depodaki sonuç dosyalarından alınmıştır ve doğruluğundan ben sorumluyum. Bölüm 7\'deki '
     'LLM deneyi ise ayrı bir çalışmadır ve Groq üzerindeki gpt-oss-20b modeliyle yapılmıştır.')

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
para('Kod, testler, test listeleri, dondurma kayıtları ve maskeli sonuç dosyaları '
     'https://github.com/SametBozdogan/secretguard deposunda (CredData verisi depoya dahil değil). Yeniden üretim '
     'komutları README.md ve docs/FINAL_PROGRESS.md dosyalarında.', size=9, italic=True)

target = OUT / 'SecretGuard_Final_Rapor.docx'
doc.save(target)
print('Wrote', target)
