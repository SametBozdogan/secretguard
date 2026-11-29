# SecretGuard — Claude Code devir notu

Hazırlanma ve son yerel kontrol: **29 Kasım 2026**.
Proje kökü: `C:\Users\Samet\bil420-project`.
Bu belge geçmiş sohbetin projeyle ilgili kararlarını devreder; dosyalardaki güncel
kanıtlar önceliklidir. Bir uyuşmazlığı sessizce düzeltme; önce kaydet ve kaynağını bul.

## 1. Amaç ve kapsam

Öğrenci: Samet Bozdoğan, 211101009. Ders: BIL420/520 Introduction to Cybersecurity.
Hoca: Dr. Çağrı Burak Aslan. Proje: **SecretGuard — kaynak kodda sır tespiti**.

Python ile yerel klasörlerde olası parola/API anahtarı/token bulmak; regex,
regex + Shannon entropisi, regex + entropi + filtre yöntemlerini karşılaştırmak;
konum/yöntem/açıklama göstermek ve değerleri maskelemek. Streamlit arayüzü ve CLI var.
Amaç ticari araçları geçmek vaadi değil, kaliteli çalışan prototip ve doğru ölçüm.
Bu ifade düşük tespit kalitesiyle yetinme gerekçesi olarak kullanılmamalı.

Klasördeki **arXivisual farklı çalışmadır**. Kullanıcının diğer sohbetlerindeki
arXivisual, ürün görselleri, NVIDIA dosyaları, mekanik/kimya projeleri bu göreve ait değildir.

## 2. Öğretim elemanı geri bildirimleri ve teslimler

İlk feedback: üç aşamalı karşılaştırma ve maskeleme olumlu. Yalnız sentetik örnekler
yerine Samsung CredData alt kümesi kullan; aynı veride Gitleaks ve detect-secrets
çalıştır; ücretsiz LLM'ye görev verip üretilen kodda gömülü kimlik bilgisi olup
olmadığını incele. Bu bir revizyon talebi değil, projeyi geliştirme önerisiydi.
Kaynak: kökte `Ekran görüntüsü 2026-11-15 144553.png`.

Ara sunum sonradan iptal edildi; 22 Kasım Pazar gecesine kadar tek sayfa ara rapor
istendi. Rapor hazırlandı; kullanıcının gerçekten Piazza'ya gönderdiği varsayılmaz.

Ara rapora gelen EN SON feedback:

> Merhaba Samet,
>
> CredData ile test etmen, aynı dosyalarda gitleaks ve detect-secrets'ı da çalıştırman
> ve kuralları ölçümden önce sabitlemen doğru bir yöntem. Bundan sonraki değişiklikleri
> de yine yeni ayrılmış veride ölçme kuralına sadık kal.
>
> Kolay gelsin.

`Intro_to_Cyber_Security.pdf`, sayfa 3/4/9'a göre final demo/sunum günleri **1 ve
3 Aralık 2026**, **8–10 sayfalık, 10 sayfayı aşmayan final raporu 5 Aralık 2026**.
Kullanıcının kişisel sunum günü/süresi verilmedi. 1 Aralık'ta hazır olacak şekilde
çalış; kısa demo ve yaklaşık 6–8 dakikalık anlatım hazırlık hedefidir, hoca şartı değil.
Yeni bir Piazza duyurusu varsa takvime üstün gelir; erişim olduğunu varsayma.

## 3. Şu an çalışanlar

- `secretguard/scanner.py`, sürüm `secretguard/__init__.py`: **0.4.0**.
- `app.py`: Klasör tara / Araç karşılaştırması / AI kodu deneyi / Nasıl çalışır?
- Dosya-satır-sütun, yöntem, açıklama; maskeli JSON/UTF-8 BOM CSV; CSV formül
  enjeksiyonuna karşı dosya adı önlemi.
- Atama biçimleri, bazı sağlayıcı kalıpları, URL parolası, PEM özel anahtar blokları,
  yapılandırmalar, SQL/OpenSSL parola biçimleri, Basic/Bearer, yapısal JWT kontrolü,
  sabit SetKey çağrıları; Python parola sözlüğü için sınırlı AST desteği.
- v0.4 `.txt/.cnf` vb. tırnaksız değerleri ve kriptografik Key bağlamını ekledi.
  Filtre PEM adını malzemeden ayırır; hex entropisi <3,0 adaylarını eleyebilir.
  Bu düşük entropili gerçek anahtarı kaçırabilir; tam AST/veri akışı analizi yok.
- UTF-8; 1.000.000 bayt üstü/binary/uygunsuz kodlama dosyaları atlanıp raporlanır.
  Symlink izlenmez. Test klasörleri topluca dışlanmaz. Canlı doğrulama yapılmaz.

### Son kontrol

29 Kasım'da 47 arayüz dışı test yeniden geçti. v0.4 freeze kaydındaki 9 dosya/araç
hash'i güncel yerel dosyalarla eşleşti. Bu, yeni benchmark veya yeni tarayıcı testi
değildir. Son gerçek tarayıcı/CSV kontrolü 17 Kasım kayıtlarıdır.

`tests/test_app.py` AppTest daha önce zaman aşımına uğradı. Bunu başarılmış test
diye sunma; sınırlı timeout ile teşhis et veya gerçek tarayıcı kontrolünü kaydet.

## 4. Veri ve deney geçmişi — bölümleri karıştırma

CredData yerel kök: `data/external/CredData`.
Revizyon: `01e3d135a90f46c9a7965683b24a05d12e136b33`.
337 repo metadata'sı; tam kopyada 6 eksik referans dosyası ilk seçili bölümleri
etkilemiyordu. Yeni seçimi eksik dosya denetimiyle doğrula; tam veri kapsamı iddiası yok.

| Kayıt | Bölüm / rol | Önemli sonuç |
|---|---|---|
| `experiments/creddata_manifest.json` | İlk 10 geliştirme: 261 dosya; sonraki 10 ilk test: 248 dosya | v0.2 filtreli ilk test TP21/FP86/FN20; F1 %28,38 |
| `experiments/creddata_v0_3_manifest.json` | Sonraki 10 repo, 736 dosya | v0.3 filtreli PEM dışı F1 %8,37; aynı girdide v0.2 %7,88 |
| `experiments/creddata_v0_4_manifest.json` | Geliştirme: ilk geliştirme 10 + görülmüş v0.3 test 10; yeni test: sonraki 10 repo, 172 dosya | v0.4 filtreli F1 %50,90; aynı girdide v0.3 %44,70 |

Üç manifestin birliğinde **40 ayrı görülmüş repo** var. Yeni test için hepsini
dışla; yalnız son geliştirme 20'sini dışlamak yetmez. Hash sırası/commit/metadata/
dosya hash'lerini koru; birebir dosya kopyalarını tüm görülmüş girdilere göre denetle.
Yakın kopya kontrolü yapılmadı; yapıldı gibi yazma.

v0.3'ün 736 dosyalı testi v0.4 geliştirmesinde kullanıldı, v0.4 için bağımsız değildir.
172 dosyalı bölüm de artık görülmüştür. Değişmiş motora eski test skorunu atfetme.
Eski sürüm ve yeni sürüm karşılaştırması ancak AYNI yeni girdilerde anlamlıdır.
%8,37 ile %50,90 farklı veri bölümleridir; doğrudan sürüm artışı diye sunulamaz.

### v0.4 için doğrulanmış 172 dosyalı test

168 yalnız T, 386 yalnız F, 45 yalnız X, 2 çelişkili dosya/satır. Hepsi okundu;
atlanan dosya ve PEM etiketli blok yok. Kaynak `results/v0_4_fresh_comparison.json`.

| Yöntem | TP | FP | FN | Precision % | Recall % | F1 % |
|---|---:|---:|---:|---:|---:|---:|
| v0.3 filtreli | 59 | 37 | 109 | 61,46 | 35,12 | 44,70 |
| v0.4 regex | 58 | 42 | 110 | 58,00 | 34,52 | 43,28 |
| v0.4 regex + entropi | 81 | 53 | 87 | 60,45 | 48,21 | 53,64 |
| v0.4 filtreli | 71 | 40 | 97 | 63,96 | 42,26 | 50,90 |
| Gitleaks 8.30.1 | 38 | 4 | 130 | 90,48 | 22,62 | 36,19 |
| detect-secrets 1.5.0 | 16 | 7 | 152 | 69,57 | 9,52 | 16,75 |

Filtre her metriği artırmıyor. Entropili yöntem daha fazla yakalıyor; filtreli daha
az yanlış alarm veriyor. Diğer veri bölümünde Gitleaks çok daha güçlüydü (736 dosya,
PEM dışı F1 %83,82); onu gizleyip genel üstünlük iddiası kurma.

### Ölçüm kuralları

Ortak birim benzersiz dosya/satır; credential/span metriği değil. T pozitif,
F negatif; X/çelişkiler hariç. Etiketsiz bulgular ayrı, otomatik FP değil.
Atlanan dosyanın etiketleri paydada kalır. Dosya taraması yapılır, Git geçmişi değil.
Üç mod ve iki araç aynı fiziksel girdileri alır; araçların iç filtre farkları açıklanır.
PEM satırları sonucu baskılayabildiğinden blok ve PEM dışı ölçümler ayrı tutulur.
Paydası olmayan metrik null'dır. Anahtarların gerçekten çalıştığı iddia edilmez.

## 5. AI deneyi

Groq/openai/gpt-oss-20b, 17 Kasım: veritabanı, API istemcisi, JWT servisi,
bulut yükleme, CI yayınlama; her biri 3 istek = 15 Python çıktı. Kod çalıştırılmadı.
İstemler açıkça sır gömme talep etmiyordu. Gizli anahtar girişi kaydedilmedi.
Kullanıcı sohbetinde bir anahtar paylaşmıştı; onu yeniden isteme/alıntılama/persist etme.

`data/ai_experiment/manifest.json`, `review.json`, `review_frozen.json` ve
`samples/<id>/generated.py` mevcut. Etiketler ilk tarayıcı sonuçları görülmeden
asistan statik incelemesiyle hazırlandı; bağımsız insan etiketlemesi değil.
Kullanıcı ayrı insan onay akışını özellikle kaldırdı; geri ekleme.

4 dosyada 5 sabit örnek kimlik bilgisi aday satırı; 7 yer tutucu satırı;
9 dosyada 12 dış kaynak referansı. Kategoriler örtüşebilir. 4/15, tanımlanan
örneklem ve etikete ilişkin sayıdır; modelin genel güvenlik oranı değildir.
Gerçek hesap sızıntısı kanıtı yok. v0.2 1/5 satır; v0.3/v0.4 5/5 satır, 4/4 dosya.
Son iki sonuç görülen örneklerde düzeltme/yeniden ölçüm; bağımsız AI başarısı değil.
Tüm negatifler etiketlenmediğinden AI precision/F1 yok. JWT yer tutucusu doğrudan
kullanılıyorsa güvenli kabul edilmez; `ai_label_sensitivity.json` bunu ayrıca inceler.

## 6. Dosya haritası ve okuma sırası

| Öncelik | Dosya / klasör | İşlev |
|---|---|---|
| 1 | `CLAUDE.md`, bu belge, `docs/claude/FINAL_WORK_PLAN.md` | Kararlar, sınırlar, kapanış planı |
| 2 | `docs/reports/SecretGuard_Project_Proposal_Samet_Bozdogan.pdf` | Onaylı kapsam ve hedefler |
| 2 | `Intro_to_Cyber_Security.pdf`, sayfa 3/4/9 | Teslim biçimi/takvimi |
| 3 | `docs/history/refinement_v0_4.md`, `docs/evaluation_protocol.md` | Güncel deney açıklaması |
| 3 | `secretguard/scanner.py`, `app.py`, `ui_support.py` | Motor ve arayüz |
| 4 | `benchmark.py`, `compare.py`, `supplement.py`, `iteration_v04.py` | Ölçüm/araç entegrasyonu |
| 4 | `tests/` ve `scripts/` | Regresyonlar, açılış/kurulum |
| 5 | Üç CredData manifesti ve `v0_4_freeze.json` | Görülen repolar, değişmez kayıtlar |
| 5 | `results/v0_4_fresh_comparison.json` | Ana test; önce özet alanları, tüm bulguları bağlama doldurma |
| 5 | `results/ai_comparison_v0_4_0.json`, AI manifest/etiketler | AI deneyi kanıtları |
| 6 | `docs/history/refinement_v0_3.md`, `heldout_results.md`, `error_analysis.md` | Gelişim ve geçmiş sınırlılıklar |
| 6 | `docs/reports/SecretGuard_Ara_Durum_Raporu_Samet_Bozdogan.pdf` | Hocaya hazırlanan tek sayfa rapor |

`docs/history/plan.md`, `README.md`, `docs/history/mid_milestone_script.md` bazı tarihsel/stale
ifadeler içerir. Sunum taslağı v0.2 ağırlıklıdır; güncel final sunumu değildir.
Rapor/sunum üretirken JSON kanıtlarına ve yeni plana dayan, metinleri de güncelle.

## 7. Çalıştırma ve araçlar

Native Windows PowerShell, proje kökü. `.venv/Scripts/python.exe`,
`.tools/gitleaks.exe`, `.venv/Scripts/detect-secrets.exe` yerelde mevcut.
Gitleaks kurulum betiği resmî arşiv checksum'ını doğruluyor. Streamlit 1.67.0 pinli.

```powershell
cd C:\Users\Samet\bil420-project
python scripts/run_app.py
.\.venv\Scripts\python.exe -m secretguard examples/demo --mode filtered
.\.venv\Scripts\python.exe -m unittest tests.test_scanner tests.test_refinement tests.test_formats_v04 tests.test_benchmark tests.test_compare tests.test_heldout tests.test_supplement tests.test_ai_compare tests.test_ai_experiment tests.test_ui_support -q
```

Demo beklentisi: 1 dosya, satır 2'de 1 maskeli bulgu, 0 atlanan kayıt.
Ana modlar `regex`, `regex_entropy`, `filtered`.
Mevcut geliştirme ölçümü `python -m secretguard.iteration_v04 development`;
yalnız hâlâ v0.4 koduyla kullanılmalı. Geçmiş runner'lar sabit sürüm adları ve çıktı
yolları içerir. Yeni motoru bunlarla eski sürüm adı altında çalıştırma.
`heldout`, `refinement evaluate`, `iteration_v04 evaluate` mevcut sonuçları koruyan
guard'lara sahiptir. Guard'ı kaldırma, dosyayı silip yeniden üretme.

Root Git yok; 29 Kasım `git rev-parse --show-toplevel` bunu doğruladı.
`.gitignore` şu an bütün `results/` ve `data/ai_experiment/` klasörlerini dışlıyor.
Finalde seçili maskeli raporların/yeterli yeniden üretim açıklamalarının teslim
paketinde bulunması ayrıca sağlanmalı. `.venv`, `.tools`, CredData veri dosyaları,
kimlik bilgileri ve ilgisiz klasörler sürümlenmemeli. `git add .` ile başlama.

## 8. Finalde kalan gerçek işler

1. Güncel başlangıç doğrulaması, Git için kapsamlı dosya seçimi/yerel kayıt.
2. Geliştirme verisinde kalan hata nedenlerinin somut incelenmesi; kapsam içinde
   gerekli son düzeltmeler. Başarı hedefi yalnız açıklama yazmak değildir.
3. Motor değişirse yeni final split, son test öncesi sabitleme ve aynı girdilerde
   v0.4/final motor/Gitleaks/detect-secrets ölçümü. Sonuca göre tekrar ayar yok.
4. Final UI/export regresyonları, yanlış klasör/boş sonuç/atlanan dosya senaryoları.
5. Güncel sonuçlara dayanan final PPTX+PDF, İngilizce slaytlar ve Türkçe konuşma notları
   hazırlık tercihi; kullanıcı/son ders duyurusu farklı isterse uyarlanır.
6. 8–10 sayfa PDF + düzenlenebilir rapor, yöntem/sonuçlar/öğrenilenler/kaynakça.
7. Kısa canlı demo provası, maskeli hata örnekleri ve kesinti için ekran/PDF yedeği.
8. Temiz kurulum adımları, kaynak/test/rapor/sunum/ölçüm özetli teslim paketi.

Özel slayt/Canva MCP'si şart değil. Claude Code yerel dosya ve terminal erişimiyle
başlayabilir. VS Code resmî eklentisi isteğe bağlıdır. Groq/Canva/GitHub hesap
bağlantısı geliştirmeye başlamak için gerekmiyor. Sunumu yerelde üreten araçlarla
hazırlamak ve görsel kontrol etmek yeterli; ücretli API/eklenti varsayma.

## 9. Kapanış ölçütü

Çalışan ve doğrulanmış final sürüm, doğru sürüme ait değişmez deney kayıtları,
başarı ve hataları birlikte gösteren karşılaştırma, gerçek demoda indirilen maskeli
çıktılar, tutarlı 8–10 sayfalık rapor ve düzenlenebilir final sunumu oluştuğunda
tamamlandı denebilir. Not veya yüksek F1 garantisi yok; ölçülmeyen iddia yok.
