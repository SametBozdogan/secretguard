"""Run with: python -m streamlit run app.py"""
import json
from datetime import datetime, timezone
from pathlib import Path
import time
import streamlit as st

from secretguard import __version__
from secretguard.scanner import MODES, scan_directory
from secretguard.ui_support import MODE_NAMES, check_target, csv_bytes, finding_rows, load_comparison, load_ai_comparison, load_fresh_comparison

PROJECT = Path(__file__).resolve().parent
st.set_page_config(page_title='SecretGuard', page_icon='🛡️', layout='wide')
st.title('SecretGuard')
st.caption('Kaynak kodundaki olası sırları bul, konumlarını incele, yöntemleri karşılaştır.')
with st.sidebar:
    st.header('Çalışma alanı')
    page = st.radio('Ekran', ['Klasör tara', 'Araç karşılaştırması', 'AI kodu deneyi', 'Nasıl çalışır?'], key='page')
    st.divider()
    st.caption(f'Yerel uygulama · v{__version__}')
    st.caption('Sır değerleri sonuçlarda ve indirmelerde maskelenir. Tarama sırasında dosyalar dış servislere gönderilmez.')

if page == 'Klasör tara':
    st.subheader('Klasör taraması')
    st.write('Bu bilgisayardaki klasörün yolunu girin. Başlangıç için sahte değerler içeren demo klasörü hazır.')
    with st.form('scan_form'):
        target = st.text_input('Klasör yolu', value=str(PROJECT / 'examples/demo'), key='target')
        mode = st.selectbox('Tespit yöntemi', MODES, index=2, format_func=lambda m: MODE_NAMES[m], key='mode')
        submitted = st.form_submit_button('Taramayı başlat', type='primary')
    if submitted:
        st.session_state.pop('scan_report', None)
        try:
            path = check_target(target, PROJECT)
            started = time.perf_counter()
            with st.spinner('Dosyalar taranıyor…'):
                report = scan_directory(path, mode).to_dict()
            report.update({'target': str(path), 'version': __version__,
                           'created_at': datetime.now(timezone.utc).isoformat(),
                           'seconds': round(time.perf_counter() - started, 3)})
            st.session_state['scan_report'] = report
        except ValueError as error:
            st.error(str(error))
        except OSError:
            st.error('Klasör okunamadı. Erişim izinlerini kontrol edin.')
    report = st.session_state.get('scan_report')
    if report:
        st.caption(f"Son tarama: {report['target']} · {MODE_NAMES[report['mode']]} · {report['seconds']} saniye")
        columns = st.columns(3)
        columns[0].metric('Okunan dosya', report['scanned_files'])
        columns[1].metric('Olası sır bulgusu', len(report['findings']))
        columns[2].metric('Atlanan kayıt', len(report['skipped']))
        if report['skipped']:
            st.warning('Bazı dosyalar okunamadı veya kapsam dışında kaldı. Ayrıntıları aşağıdan inceleyin.')
            with st.expander('Atlanan dosyalar ve nedenleri'):
                st.dataframe(report['skipped'], hide_index=True, width='stretch')
        rows = finding_rows(report)
        if rows:
            selection = st.selectbox('Dosyaya göre filtrele', ['Tüm dosyalar'] + sorted({r['Dosya'] for r in rows}))
            shown = rows if selection == 'Tüm dosyalar' else [r for r in rows if r['Dosya'] == selection]
            st.dataframe(shown, hide_index=True, width='stretch')
            st.caption('Bulgular inceleme gerektirir. Bir bulgu, çalışır durumda bir kimlik bilgisi bulunduğu anlamına gelmez.')
        else:
            st.info('Bu yöntemle bulgu bulunmadı. Bu sonuç klasörde hiç sır bulunmadığını garanti etmez.')
        left, right = st.columns(2)
        left.download_button('Tüm sonuçları JSON indir', json.dumps(report, ensure_ascii=False, indent=2),
                             'secretguard_scan.json', 'application/json')
        right.download_button('Tüm bulguları CSV indir', csv_bytes(rows), 'secretguard_findings.csv', 'text/csv', disabled=not rows)
elif page == 'Araç karşılaştırması':
    st.subheader('Ölçülmüş araç sonuçları')
    labels = {'Final değerlendirme (v0.5)': '0.5.0', 'Yeni değerlendirme (v0.4)': '0.4.0', 'Yeni değerlendirme (v0.3)': '0.3.0'}
    split_label = st.selectbox('Veri bölümü', [*labels, 'İlk bağımsız değerlendirme (v0.2)', 'İlk geliştirme (v0.2)'], key='comparison_split')
    fresh = split_label in labels
    experiment_version = labels.get(split_label, '0.2.0')
    split = 'evaluation' if split_label.startswith('İlk bağımsız') else 'development'
    if fresh:
        st.info('Önceden ayrılan yeni 10 repoda iki motor sürümü, Gitleaks ve detect-secrets aynı dosyalarda, kurallar sabitlendikten sonra bir kez çalıştırıldı. Her sürümün değerlendirme bölümü farklıdır; bölümler arası skorlar karşılaştırılmaz.')
        if experiment_version == '0.5.0':
            st.caption('Final bölümü: daha önce görülen 40 reponun hiçbirini içermez. v0.5 kuralları yalnız bu 40 geliştirme reposunda ayarlandı.')
        else:
            st.caption(f'Bu bölüm v{experiment_version[:3]} için bağımsızdı; sonraki sürümün geliştirmesinde kullanıldı.')
    elif split == 'evaluation':
        st.info('10 repo · 248 ortak dosya. Önceden ayrılmış veride, sabitlenmiş v0.2 kurallarıyla ölçüldü.')
        st.warning('SecretGuard 247 dosya okudu; 1 dosya 1 MB sınırı nedeniyle atlandı. Atlanan dosyanın etiketleri ölçüm paydasında tutuldu.')
    else:
        st.info('10 repo · 261 ortak dosya. SecretGuard bu veriye bakılarak geliştirildi; bağımsız test değildir.')
    view = st.radio('Ölçüm kapsamı', ['PEM dışı satırlar', 'Tüm etiketli satırlar', 'PEM blokları'], horizontal=True)
    try:
        if fresh:
            rows, fresh_result, historical = load_fresh_comparison(PROJECT, view, experiment_version)
            st.caption(f"Ortak girdi: {fresh_result['input_files']} dosya · Okunan: {fresh_result['secretguard']['scanned_files']} · Atlanan: {len(fresh_result['secretguard']['skipped_files'])}")
        else:
            rows, historical = load_comparison(PROJECT, view, split)
        if historical:
            st.warning('Bu sonuçlar motorun önceki sürümüne aittir; mevcut taramayla karıştırmayın.')
        st.dataframe(rows, hide_index=True, width='stretch')
        st.vega_lite_chart({
            'data': {'values': rows},
            'height': 260,
            'mark': {'type': 'bar', 'color': '#83c9ff', 'cornerRadiusEnd': 3},
            'encoding': {
                'y': {'field': 'Araç / yöntem', 'type': 'nominal', 'sort': None,
                      'axis': {'title': None, 'labelLimit': 350}},
                'x': {'field': 'F1 (%)', 'type': 'quantitative',
                      'scale': {'domain': [0, 100], 'nice': False},
                      'axis': {'title': 'F1 (%)', 'values': [0, 20, 40, 60, 80, 100]}},
                'tooltip': [{'field': 'Araç / yöntem', 'type': 'nominal'},
                            {'field': 'F1 (%)', 'type': 'quantitative', 'format': '.2f'}],
            },
        }, width='stretch')
        st.download_button('Bu tabloyu CSV indir', csv_bytes(rows), 'secretguard_comparison.csv', 'text/csv')
        if view == 'PEM blokları':
            if fresh:
                count = fresh_result['supplementary_views'][f'{experiment_version} filtered']['pem_annotation_blocks']
                st.caption(f'Bu bölümde {count} etiketli PEM bloğu var. Blok ve satır sonuçları ayrı değerlendirilir.')
            elif split == 'evaluation':
                st.caption('Bu bölümde etiketli PEM bloğu yok. Boş metrikler başarı veya başarısızlık anlamına gelmez.')
            else:
                st.caption('İki etiketli özel anahtar bloğu var; üç araç da ikisini buldu. Negatif blok örneği yok; bu küçük örneklem genellenemez.')
        else:
            st.caption('Precision, recall ve F1 yalnız T/F etiketli kapsam içindir. X ve çelişkili etiketler dışlanır. Etiketsiz bulgular otomatik yanlış alarm sayılmaz.')
            st.caption('Uzun bir PEM anahtarını çok sayıda satır olarak saymak sonucu etkiler. PEM dışı görünüm bu etkiyi ayırır.')
    except (OSError, ValueError, KeyError):
        st.warning('Doğrulanmış karşılaştırma dosyaları hazır değil. Önce karşılaştırma ve ek ölçüm komutlarını çalıştırın.')
elif page == 'AI kodu deneyi':
    st.subheader('AI tarafından üretilen kodlar')
    try:
        ai_version = st.selectbox('Motor sürümü', ['0.5.0', '0.4.0', '0.3.0', '0.2.0'])
        rows, model, historical = load_ai_comparison(PROJECT, ai_version)
        st.info(f'Groq / {model} · 5 görev × 3 ayrı istek = 15 Python dosyası. Üretilen kodlar çalıştırılmadı.')
        if historical:
            st.warning('Bu deney motorun önceki sürümüne ait; mevcut sürümün sonucu olarak yorumlamayın.')
        if ai_version != '0.2.0':
            st.caption(f'v{ai_version}, daha önce incelenmiş aynı 15 çıktıda yeniden ölçüldü; yeni bağımsız AI testi değildir.')
        st.write('Tarama öncesi statik inceleme: 4 dosyada sabit örnek kimlik bilgisi adayı, 7 dosyada yer tutucu, 9 dosyada dış kaynak kullanımı. Kategoriler örtüşebilir.')
        st.dataframe(rows, hide_index=True, width='stretch')
        st.download_button('AI karşılaştırmasını CSV indir', csv_bytes(rows), 'secretguard_ai_comparison.csv', 'text/csv')
        st.caption('Etiketler tarayıcı sonuçları görülmeden asistan tarafından hazırlandı; bağımsız insan incelemesi değildir.')
        st.warning('Gerçek hesap sızıntısı kanıtı yok. Diğer satırlar eksiksiz negatif etiketlenmediği için precision ve F1 hesaplanmadı.')
        st.markdown('**Temel bulgu:** İlk sürüm kullanıcı sözlüğündeki parolaları kaçırdı; v0.3 doğrudan parola karşılaştırmasında kullanılan Python sözlüklerini de inceler.\n\n'
                    '**İnceleme notu:** Üç JWT örneğinde yer tutucu biçimli imzalama anahtarı doğrudan kullanılıyor; yer tutucu etiketi güvenli kullanım anlamına gelmez.\n\n'
                    '**Diğer riskler:** İki örnekte HTTP, üç CI örneğinde parolalı komutun loglanma olasılığı görüldü. Bunlar sır tespiti skoruna eklenmedi.')
    except (OSError, ValueError, KeyError):
        st.warning('AI karşılaştırması veya dondurulmuş etiket dosyaları hazır değil ya da eşleşmiyor.')
else:
    st.subheader('Üç yöntem, tek tarama motoru')
    st.markdown('**Regex:** Sır atamalarını, sağlayıcı kalıplarını, URL parolalarını ve özel anahtar bloklarını arar.\n\n'
                '**Regex + entropi:** Rastgele görünen dizeleri ek aday olarak değerlendirir; daha fazla inceleme yükü oluşturabilir.\n\n'
                '**Regex + entropi + filtre:** Açık yer tutucuları eler; genel entropi adaylarında sırla ilişkili bağlam arar. '
                'v0.5 ile OID/şablon değerleri, kendi adını taşıyan sabitler, yerelleştirme katalogları, hata tabloları, '
                'Go struct tag ve anotasyon değerleri de elenir. Zayıf parolalar (ör. "password") elenmez.')
    st.write('UTF-8 metin dosyaları taranır. 1 MB üzeri dosyalar ve desteklenmeyen kodlamalar atlanıp raporlanır. Test klasörleri taramaya dahildir.')
    st.write('JSON ve CSV çıktıları yalnız maskelenmiş bulgu bilgilerini içerir. Dosyalar değiştirilmez; kimlik bilgilerinin canlı geçerliliği sorgulanmaz.')
