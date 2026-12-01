# SecretGuard

Kaynak koddaki sabit kimlik bilgilerini (parola, API anahtarı, token, özel anahtar) yerel
olarak arayan Python aracı. BİL420/520 Introduction to Cybersecurity dönem projesi,
Samet Bozdoğan (211101009). **Güncel motor: v0.5.0** (final sürüm, dondurulmuş).

- Üç yöntem: `regex`, `regex_entropy` (Shannon entropisi), `filtered` (bağlam filtreleri).
- Her bulgu: dosya, satır, sütun, yöntem ve açıklama. Değer her yerde `[REDACTED]`;
  bulgu nesnesi ham değeri, satırı veya hash'i hiç tutmaz.
- Çevrimdışı çalışır; kimlik bilgilerini çevrimiçi doğrulamaz; Git geçmişini taramaz.

## Kurulum ve çalıştırma (Windows PowerShell, proje kökü)

Python 3.11+ gerekir. Arayüz (ilk çalıştırmada `.venv` oluşturup Streamlit 1.67.0 kurar):

```powershell
python scripts/run_app.py
```

Uygulama yalnız `http://127.0.0.1:8501` adresinde açılır; terminal açık kalmalıdır.
Komut satırı:

```powershell
.\.venv\Scripts\python.exe -m secretguard examples/demo_methods --mode filtered
```

Demo klasörleri (sahte değerler): `examples/demo` (1 bulgu), `examples/demo_methods`
(regex 8 / regex+entropi 9 / filtreli 3 bulgu), `examples/demo_empty` (0 bulgu, 1 binary atlama).

Testler (65 test, Streamlit AppTest dahil; 29 Kasım 2026'da geçti):

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_scanner tests.test_refinement tests.test_formats_v04 tests.test_formats_v05 tests.test_final_eval tests.test_demo_methods tests.test_benchmark tests.test_compare tests.test_heldout tests.test_supplement tests.test_ai_compare tests.test_ai_experiment tests.test_ui_support tests.test_app
```

## Final sonuç (v0.5, ayrılmış 10 yeni repo, 657 dosya, tek çalıştırma)

PEM dışı etiketli satırlar (benzersiz dosya/satır, yalnız T/F):

| Yöntem | TP | FP | FN | Precision % | Recall % | F1 % |
|---|---:|---:|---:|---:|---:|---:|
| v0.4 filtreli (aynı girdi) | 893 | 648 | 132 | 57,95 | 87,12 | 69,60 |
| v0.5 regex+entropi | 961 | 752 | 64 | 56,10 | 93,76 | 70,20 |
| **v0.5 filtreli** | **907** | **643** | **118** | **58,52** | **88,49** | **70,45** |
| Gitleaks 8.30.1 | 142 | 3 | 883 | 97,93 | 13,85 | 24,27 |
| detect-secrets 1.5.0 | 326 | 77 | 699 | 80,89 | 31,80 | 45,66 |

Kaynak: `results/final_comparison.json`. Tüm görünümler ve yorum: `docs/FINAL_PROGRESS.md`.
Farklı veri bölümlerinin skorları (v0.2–v0.4 testleri) birbiriyle karşılaştırılamaz.

## Değerlendirme protokolü

Veri: Samsung CredData (yerel kopya `data/external/CredData`, revizyon `01e3d135`; depoya
dahil değildir). Her motor sürümü, daha önce görülen tüm repolar dışlanarak SHA-256 sırasıyla
seçilen yeni 10 repoda, kurallar dondurulduktan sonra bir kez ölçüldü. Final için:

```powershell
.\.venv\Scripts\python.exe -m secretguard.final_eval reserve      # bölümü ayır (yapıldı)
.\.venv\Scripts\python.exe -m secretguard.final_eval development  # yalnız 40 geliştirme reposu
.\.venv\Scripts\python.exe -m secretguard.final_eval freeze       # hash kaydı (yapıldı)
.\.venv\Scripts\python.exe -m secretguard.final_eval evaluate     # tek seferlik test (yapıldı)
```

`reserve`, `freeze` ve `evaluate` mevcut kayıtların üzerine yazmayı reddeder. Eski sürümlerin
manifestleri, dondurulmuş motorları ve sonuçları (`experiments/`, `results/`) korunur.
Harici araçlar: `python scripts/run_comparison.py` detect-secrets 1.5.0'ı kurar, Gitleaks
8.30.1'i resmî sürümden indirip checksum ile doğrular (`.tools/`, depoya dahil değil).

## Teslim dosyaları

| Dosya | İçerik |
|---|---|
| `docs/final/SecretGuard_Final_Sunumu.pptx` / `.pdf` | 4 dk sunum: 6 slayt (canlı demo dahil) + 7 yedek slayt; Türkçe slaytlar ve konuşmacı notları |
| `docs/final/SecretGuard_Final_Rapor.docx` / `.pdf` | 8 sayfalık Türkçe final rapor |
| `docs/final/KONUSMA_VE_DEMO_NOTLARI.md` | Süre planı, demo adımları, olası sorular |
| `docs/final/build_slides.js`, `build_report.py`, `export_pdf.ps1` | Belgeleri sonuç dosyalarından yeniden üretir |
| `docs/FINAL_PROGRESS.md` | Final çalışma kaydı: komutlar, kararlar, sonuçlar |

Belge üreticileri ayrı bir araç klasörü kullanır (`.work-docs/`, depoya dahil değil):
`pptxgenjs@3.12.0` (npm) ve `python-pptx`, `python-docx`, `matplotlib` (pip). PDF dışa
aktarımı yerel Microsoft Office ile yapılır.

## Depo yapısı

| Klasör | İçerik |
|---|---|
| `secretguard/` | Tarayıcı motoru (`scanner.py`), CLI, değerlendirme ve karşılaştırma modülleri |
| `app.py`, `scripts/` | Streamlit arayüzü, başlatıcı ve harici araç kurulum betiği |
| `tests/` | Birim, regresyon ve AppTest testleri |
| `examples/` | Sahte değerli demo klasörleri |
| `experiments/` | Veri bölümü manifestleri, dondurma kayıtları, dondurulmuş motor kopyaları |
| `results/` | Maskeli ölçüm sonuçları (JSON) ve arayüz kontrol ekran görüntüleri |
| `docs/` | Final teslim belgeleri, çalışma kaydı ve tarihsel notlar (`docs/README.md`) |

CredData, LLM ile üretilen örnekler ve araç ortamları depoya dahil değildir.

## Sınırlılıklar

Final testte precision ~%59 (PEM dışı); yanlış alarmların çoğu test verisi ve arayüz
metinleri. Ölçüm satır düzeyindedir. 1 MB üzeri, binary ve UTF-8 olmayan dosyalar atlanıp
raporlanır. Test klasörleri ve zayıf parolalar bilinçli olarak elenmez. AI deneyi (15 çıktı)
küçük bir örneklemdir; v0.3–v0.5'in 5/5 sonucu bilinen örneklerde yeniden ölçümdür.
Geçmiş sürüm ayrıntıları: `docs/history/refinement_v0_3.md`, `docs/history/refinement_v0_4.md`.
