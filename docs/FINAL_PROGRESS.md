# SecretGuard — final ilerleme kaydı

Son güncelleme: 29 Kasım 2026 (Claude Code oturumu).

## 1. Başlangıç doğrulaması (tamamlandı, 29 Kasım)

| Kontrol | Komut / kaynak | Sonuç |
|---|---|---|
| 47 arayüz dışı test | `.venv\Scripts\python.exe -m unittest tests.test_scanner ... tests.test_ui_support -q` | 47/47 OK |
| Demo | `python -m secretguard examples/demo --mode filtered` | 1 dosya, satır 2'de 1 maskeli bulgu, 0 atlanan |
| v0.4 freeze hash'leri | `sha256sum` ile `experiments/v0_4_freeze.json` içindeki 9 dosya | 9/9 eşleşti; `frozen_v0_4_scanner.py` = güncel `scanner.py` |
| v0.4 172 dosyalık test tablosu | `results/v0_4_fresh_comparison.json` | Devir belgesindeki TP/FP/FN değerleriyle birebir aynı |
| Görülmüş repo birliği | üç manifest | 40 ayrı repo (10 ilk geliştirme, 10 v0.2 test, 10 v0.3 test, 10 v0.4 test) |
| Git | — | Kök klasör hâlâ Git deposu değil |

Not (şeffaflık): `meta/` klasöründeki alfabetik ilk CSV'nin (repo `00408ef6`) başlık ve ilk
birkaç satırı sütun adlarını görmek için yanlışlıkla ekrana basıldı. Bu satırlar yalnız
dosya yolu/satır/etiket/kategori içeriyordu; kaynak kodu veya değer içermiyordu. Bu repo
yeni final bölümüne düşerse bu durum sonuç kaydında belirtilecek.

## 2. Final test bölümü ayırma (tamamlandı, motor değişikliğinden ÖNCE)

- Komut: `.venv\Scripts\python.exe -m secretguard.final_eval reserve`
- Çıktı: `experiments/creddata_final_manifest.json`
  (SHA-256 `7710629c5ca65f2604e12c8dfb1d66a63755da85483e608f4ac8f22fbde719dc`).
- Geliştirme: görülmüş 40 reponun tamamı. Final test: 40'ı dışladıktan sonra SHA-256
  sırasındaki sonraki 10 repo: `afdd01d8, 8f4427e8, b6263275, 7ba140d7, a0abd87c,
  9128de73, f5e5719b, 92f440ce, 387016a6, 4dccc5be` — 657 dosya.
- Tam dosya kopyası (40 reponun tüm dosyalarına göre): 0. Eksik dosyalı repo: 0
  (politika: eksik dosyalı repo taramadan önce atlanır ve kaydedilir). Yakın kopya kontrolü yok.
- 657 dosyanın tamamı UTF-8 çözülebilir, 1 MB altı (yalnız sayım; içerik açılmadı).
- Bölümün kod/etiket/tahminleri ayar sırasında açılmadı.

## 3. Geliştirme verisinde hata analizi ve v0.5 düzeltmeleri (tamamlandı)

Yöntem: 40 geliştirme reposunda maskeli teşhis (değer aralıkları, tırnak içerikleri ve uzun
token'lar maskelendi; çıktı yalnız geçici klasörde). Her değişiklik tek tek kapatılarak
(ablation) TP kaybı ve FP kazancı ölçüldü.

Eklenen genel kurallar (v0.5.0, `secretguard/scanner.py`):

| Değişiklik | Gerekçe (geliştirme hata grubu) |
|---|---|
| camelCase/snake ad ayrıştırma (`proxyPass`, `authCode`) | `pass`/`auth code` sınırları regex'te kaçıyordu |
| `["password"] = "..."` indeks ataması | C#/JS/Python sözlük ataması kaçıyordu |
| `hexkey:/hexsalt:` OpenSSL seçenekleri | `.t/.in/.txt` test vektörleri |
| Kripto bağlamında `Salt`, `Ctrl.hexkey` adları; bağlam alanlarına IV/Nonce/Count/... | NIST/OpenSSL test vektörleri |
| `.ldif` yapılandırma uzantısı | `userPassword:` satırları |
| Filtre: OID/noktalı sayı ve `%s`/`{}` şablon değerleri | `passwordModifyOID = "1.3.6..."`, `"Bearer {}".format` |
| Filtre: değeri kendi adı olan sabitler (zayıf parola istisnası korunur) | `X_CLIENT_TOKEN_USER = "x-client-token-user"` |
| Filtre: `.strings/.po/.resx/...` yerelleştirme katalogları | Arayüz metni "Password" = "..." |
| Filtre: `AD:123:mesaj` hata tabloları, belge cümlesi değerleri | OpenSSL hata listeleri, "Secret goes here" |
| Filtre: Go struct tag, Java anotasyonu, tanımlayıcı biçimli genel `key` değerleri | `json:"token"`, `@Cacheable(key=...)` |
| Filtre: üçlü operatör `? "PASS" : "FAIL"` | koşul ifadesi |

Denenip ÇIKARILAN kurallar: `setPassword("...")` setter kuralı (+2 TP/+6 FP; test kodu F
etiketli), C bayt dizisi kuralı (0 TP/+1 FP). camelCase kuralı +8 TP/+12 FP getirdi; F1
farkı −0,0002 olduğundan recall için tutuldu.

Geliştirme sonucu (PEM dışı satırlar, filtreli; yalnız geliştirme, bağımsız iddia değil):
v0.4 TP 4844 / FP 602 / FN 326 → v0.5 TP 4929 / FP 506 / FN 241. Hiçbir filtre TP
kaybettirmedi. Tüm satırlar dahil kayıt: `results/final_development_comparison.json`
(`python -m secretguard.final_eval development`).

Testler: `tests/test_formats_v05.py` (11 test; her kural için gerçek/zararsız çift) ve
`tests/test_final_eval.py` (3 guard testi). Toplam 61 arayüz dışı test geçti (29 Kasım).

## 4. Dondurma ve final bağımsız ölçüm (tamamlandı, 29 Kasım — TEK çalıştırma)

- `python -m secretguard.final_eval freeze` → `experiments/final_freeze.json` (10 dosya/araç
  hash'i: `__init__`, scanner, benchmark, compare, supplement, final_eval, v0.4 snapshot,
  gitleaks.exe, detect-secrets.exe, final manifest) + `experiments/frozen_v0_5_scanner.py`.
- `python -m secretguard.final_eval evaluate` → `results/final_comparison.json`.
  Guard: çıktı varsa veya dondurulan bir dosya değiştiyse çalışmaz.
- Girdi: 657 dosya, 2.873 dosya/satır etiket kaydı (T 1066, F 1807, X 273 satır kaydı);
  atlanan dosya 0, taranmamış etiketli satır 0; 34 PEM bloğu (672 satır).

Tüm etiketli satırlar (benzersiz dosya/satır, yalnız T/F):

| Yöntem | TP | FP | FN | Precision % | Recall % | F1 % |
|---|---:|---:|---:|---:|---:|---:|
| v0.4 regex | 1363 | 701 | 269 | 66,04 | 83,52 | 73,76 |
| v0.4 regex+entropi | 1422 | 797 | 210 | 64,08 | 87,13 | 73,85 |
| v0.4 filtreli | 1368 | 696 | 264 | 66,28 | 83,82 | 74,03 |
| v0.5 regex | 1377 | 704 | 255 | 66,17 | 84,38 | 74,17 |
| v0.5 regex+entropi | 1436 | 800 | 196 | 64,22 | 87,99 | 74,25 |
| v0.5 filtreli | 1382 | 691 | 250 | 66,67 | 84,68 | 74,60 |
| Gitleaks 8.30.1 | 749 | 51 | 883 | 93,62 | 45,89 | 61,60 |
| detect-secrets 1.5.0 | 350 | 80 | 1282 | 81,40 | 21,45 | 33,95 |

PEM dışı satırlar (ana raporlama görünümü):

| Yöntem | TP | FP | FN | Precision % | Recall % | F1 % |
|---|---:|---:|---:|---:|---:|---:|
| v0.4 filtreli | 893 | 648 | 132 | 57,95 | 87,12 | 69,60 |
| v0.5 regex | 904 | 656 | 121 | 57,95 | 88,20 | 69,94 |
| v0.5 regex+entropi | 961 | 752 | 64 | 56,10 | 93,76 | 70,20 |
| v0.5 filtreli | 907 | 643 | 118 | 58,52 | 88,49 | 70,45 |
| Gitleaks | 142 | 3 | 883 | 97,93 | 13,85 | 24,27 |
| detect-secrets | 326 | 77 | 699 | 80,89 | 31,80 | 45,66 |

PEM blokları (34 blok): v0.5 filtreli 25/29 T blok (F1 %87,72); Gitleaks 29/29 (F1 %95,08);
detect-secrets 24/29. v0.5 PEM sonucu v0.4 ile aynı (PEM kuralı değişmedi).

Yorum (dürüst): v0.5 aynı girdide v0.4'ten tutarlı ama küçük ölçüde iyi (filtreli PEM dışı
+14 TP, −5 FP, F1 +0,85 puan). Bu bölümde FP sayısı yüksek; precision ~%58 ile asıl zayıflık.
Gitleaks çok az yanlış alarm veriyor fakat T satırlarının çoğunu kaçırıyor; detect-secrets
arada. Etiketsiz bulgular (v0.5 filtreli 541 satır) ayrı tutuldu, FP sayılmadı.
Bu test açıldıktan sonra motor/ayar değiştirilmedi.

## 5. AI yeniden ölçümü (tamamlandı)

`python -m secretguard.ai_compare` → `results/ai_comparison_v0_5_0.json` (yeni dosya; eskiler
korunur). Aynı 15 bilinen çıktı: v0.5 filtreli 5/5 sabit aday satırı, 4/4 dosya (v0.4 ile aynı).
Yer tutucu satırı uyarısı 1→3/7 (camelCase adlar). Bağımsız AI testi DEĞİL.

## 6. Arayüz, demo ve indirme kontrolü (tamamlandı, 29 Kasım)

- `app.py`/`ui_support.py`: final (v0.5) bölümü varsayılan; v0.3/v0.4/v0.2 kayıtları korunur;
  yeni final repoları klasör taramasında engellenir; `hex_option` açıklaması; AI v0.5;
  kullanımdan kalkan `use_container_width` → `width='stretch'`.
- Yeni demo klasörleri: `examples/demo_methods` (regex 8 / regex+entropi 9 / filtreli 3 bulgu;
  üç filtreli bulgu gerçek sahte sırlar) ve `examples/demo_empty` (0 bulgu, 1 binary atlama).
  Beklentiler `tests/test_demo_methods.py` ile sabit.
- Gerçek tarayıcı (Claude masaüstü yerleşik tarayıcı, 127.0.0.1:8501) kontrolü:
  `results/ui_checks/final_check.json` + `final_scan_demo_methods.jpg`, `final_comparison*.jpg`.
  JSON/CSV indirmelerinin gerçek içerikleri çekildi: 3'er `[REDACTED]`, ham değer yok.
- `tests/test_app.py`: artık zaman aşımı yok (~1,1 s). Hata adımı testte form gönderimi
  yanlış simüle edildiği için başarısızdı; düzeltildi, AI sayfası eklendi. Geçti.
- Toplam: **65 test geçti** (14 modül, AppTest dahil), 29 Kasım:
  `.venv\Scripts\python.exe -m unittest tests.test_scanner tests.test_refinement tests.test_formats_v04 tests.test_formats_v05 tests.test_final_eval tests.test_demo_methods tests.test_benchmark tests.test_compare tests.test_heldout tests.test_supplement tests.test_ai_compare tests.test_ai_experiment tests.test_ui_support tests.test_app`

## 7. Sunum, rapor ve notlar (tamamlandı, 29 Kasım)

- `docs/final/SecretGuard_Final_Sunumu.pptx` + `.pdf`: 12 slayt, İngilizce, her slaytta Türkçe
  konuşmacı notu; sayılar `results/final_comparison.json` ve `ai_comparison_v0_5_0.json`'dan
  okunur (`docs/final/build_slides.js`). PowerPoint ile açılıp PDF'e çevrildi; sayfalar görsel
  olarak kontrol edildi (taşan başlıklar düzeltildi). Not: pptx becerisinin şema doğrulayıcısı
  bu Windows yolunda kendi şema dosyalarını bulamadı; geçerlilik PowerPoint'in dosyayı
  onarmadan açması ve dışa aktarmasıyla kontrol edildi.
- `docs/final/SecretGuard_Final_Rapor.docx` + `.pdf`: Türkçe, **8 sayfa** (Word sayımı),
  6 tablo, 4 şekil, kaynakça (`docs/final/build_report.py`).
- `docs/final/KONUSMA_VE_DEMO_NOTLARI.md`: süre planı, demo adımları, olası sorular.
- Yeniden üretim: `.work-docs/` (git dışı) içinde `pptxgenjs@3.12.0`, python-pptx 1.0.2,
  python-docx 1.1.2, matplotlib 3.9.2; PDF: `powershell -ExecutionPolicy Bypass -File docs\final\export_pdf.ps1`.

**Güncelleme (29 Kasım):** Sunum 5 dakika olacak (4 dk anlatım + 1 dk soru) ve hoca demo
istiyor. Deste yeniden düzenlendi: 6 sunum slaytı (problem, akış, canlı demo, ölçüm yöntemi,
final sonuç, sonuç + LLM kodu) ve "Backup" ayracından sonra 7 yedek slayt (soru-cevap için).
Notlarda her slaydın süresi yazılı; `KONUSMA_VE_DEMO_NOTLARI.md` 4:00 süre planı ve 3 adımlı
1:20'lik demoya göre yeniden yazıldı. Rapor değişmedi. Sesli prova henüz yapılmadı.

**Güncelleme (1 Aralık):** Kullanıcı sunumu Türkçe yapacak. Tüm slayt metinleri (başlıklar,
kartlar, tablo, grafik etiketleri, bölüm adları "Sunum"/"Yedek") Türkçeye çevrildi; ondalıklar
virgülle. Sayılar aynı JSON dosyalarından okunuyor, içerik değişmedi. 13 slayt PowerPoint'ten
görüntü olarak kontrol edildi; taşan üç metin kısaltıldı. PPTX ve PDF yeniden üretildi.
Aynı gün kullanıcı isteğiyle yedek slaytlar çıkarıldı: deste artık **6 slayt** (soru-cevap için
ayrı slayt yok). Yedek slayt fonksiyonları `build_slides.js` içinde duruyor ama desteye eklenmiyor.

**Güncelleme (5 Aralık, rapor teslimi):** Raporun anlatımı sadeleştirildi (birinci tekil şahıs,
kısa cümleler); tablolar, şekiller ve sayılar değişmedi. Sona "Yapay zekâ kullanımı beyanı"
bölümü eklendi; GitHub adresi kaynakçada. Rapor 8 sayfa. Yüklenecek kopya:
`teslim/SecretGuard_Final_Rapor_Samet_Bozdogan_211101009.pdf` (git dışı, PDF'in birebir kopyası).

## 8. Git (tamamlandı, yerel)

- `git init -b main`; açık izin listesiyle 119 dosya. `.gitattributes` (`* -text`) baytları
  birebir saklar; indeksteki dosyalar `final_freeze.json` hash'leriyle eşleşti.
- Dışarıda: `.venv`, `.tools`, `.work-docs`, CredData, `data/ai_experiment`, arXivisual/NVIDIA,
  ders PDF'i, ekran görüntüsü, devir zip'i. `results/*.json` değer alanı içermediği kontrol
  edilerek eklendi.
- 30 Kasım: belgeler düzenlendi (git mv): tarihsel notlar `docs/history/`, asistan devir notları `docs/claude/`, proje önerisi `docs/reports/`; `docs/README.md` dizin açıklaması ve README'ye depo yapısı eklendi. Kod/sonuç/dondurulmuş dosyalar taşınmadı; 65 test geçti.
- 30 Kasım: kullanıcının isteğiyle GitHub CLI 2.106.0 kuruldu; herkese açık depo https://github.com/SametBozdogan/secretguard oluşturuldu ve `main` gönderildi. Uzak commit/tree hash'i yerel ile aynı (903d5ca), 120 dosya; veri/araç klasörleri yok.

## Kalanlar / kullanıcı kararı gerekenler

1. Sunumu bir kez sesli prova et (hedef 4:00, demo dahil); gerekirse notları kısalt.
2. Raporu ve slaytları kişisel olarak gözden geçir (ad, ifade, vurgu tercihleri).
3. Teslim kanalı (Piazza/e-posta) kullanıcıda.
4. Ders yeni bir duyuru yaparsa (süre/format), sunum ve rapor ona göre uyarlanmalı.
