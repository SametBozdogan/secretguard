# SecretGuard — 19 Kasım ara değerlendirme içeriği

> En güncel sürüm v0.4'tür: `docs/history/refinement_v0_4.md`. Yeni 172 dosyada aynı
> girdilerde v0.3 filtreli F1 %44,70, v0.4 %50,90; entropili mod %53,64.
> Önceki v0.3 değerlendirme bölümü v0.4 geliştirmesinde kullanıldı.
> Aşağıdaki tarihsel taslak sunum dosyasına dönüştürülmeden bu sonuçlarla yenilenmeli.

> Sürüm notu (17 Kasım): Aşağıdaki ilk taslak v0.2 sonuçlarına aittir. Güncel motor
> v0.3'tür; yeni geliştirme, 736 dosyalı değerlendirme ve AI yeniden ölçümü
> `docs/history/refinement_v0_3.md` içinde kayıtlıdır. v0.2 tablolarını güncel motor sonucu
> olarak kullanma. Canlı demo/dört indirme v0.2'de; yeni karşılaştırma ve AI ekranları
> ile iki CSV v0.3'te doğrulandı. Slayt dosyası hazırlanırken bu güncellemeler işlenmeli.

Hedef süre: yaklaşık 5–6 dakika anlatım + 2 dakika demo. Bu belge slayt içeriği ve konuşma taslağıdır; PPTX değildir.
Slayt maddeleri İngilizce, hazırlık notları Türkçedir. Sonuçlar mevcut v0.2 ölçümlerinden alınmıştır.

## Slayt 1 — Problem and objective

- SecretGuard: a local source-code secret detection tool
- Detect potential passwords, API keys and tokens
- Compare regex, entropy and filtering
- Report locations while masking sensitive values

Konuşma: “SecretGuard ile kaynak koda yanlışlıkla yazılan kimlik bilgilerini bulmayı hedefliyorum.
Üç farklı yaklaşımı uygulayıp doğru tespitlerle yanlış alarmlar arasındaki ilişkiyi inceliyorum.”

## Slayt 2 — Working prototype

- Python scanner with three selectable modes
- Quoted/config assignments, URL passwords and PEM private keys
- Streamlit interface: scan, inspect and export masked findings
- Offline scanning; no live credential verification

Konuşma: “Klasör yolunu ve yöntemi seçerek tarama yapabiliyorum. Bulgunun dosyasını, satırını ve nedenini
gösteriyorum. Değerleri maskeliyorum. Her kimlik bilgisi biçimini desteklediğimi iddia etmiyorum.”

## Slayt 3 — Changes based on feedback

- Added Samsung CredData instead of relying only on synthetic tests
- Compared Gitleaks 8.30.1 and detect-secrets 1.5.0 on the same inputs
- Reserved repositories before tuning: 261 development files / 248 evaluation files
- Added a small experiment on AI-generated code

Konuşma: “Geri bildiriminiz üzerine etiketli veri seti ve mevcut araçları ekledim.
Repo düzeyinde iki bölüm ayırdım. Kuralları yalnız geliştirme bölümünde iyileştirdim,
sonra mevcut motoru sabitleyerek ayrılmış bölümde ölçüm yaptım.”

## Slayt 4 — Held-out results

41 positive and 1,190 negative annotated lines. Unknown labels excluded.

| Method | TP | FP | FN | F1 |
|---|---:|---:|---:|---:|
| SecretGuard regex | 21 | 84 | 20 | 28.77% |
| SecretGuard regex + entropy | 24 | 104 | 17 | 28.40% |
| SecretGuard filtered | 21 | 86 | 20 | 28.38% |
| Gitleaks | 7 | 0 | 34 | 29.17% |
| detect-secrets | 17 | 65 | 24 | 27.64% |

- Same 248 input files; SecretGuard read 247 and skipped one above 1 MB
- Skipped-file labels remain in metric denominators
- Scores concern annotated lines, not all findings or individual credentials

Konuşma: “Geliştirme başarısının yeni repolara aynı düzeyde taşınmadığını gördüm.
Entropi daha fazla pozitif satır buluyor ama yanlış alarmları da artırıyor.
Gitleaks burada az bulgu üretiyor; hiç etiketli yanlış alarm vermese de birçok pozitif satırı kaçırıyor.
Bu küçük örneklemde hiçbir araç bütün ölçülerde üstün değil.”

## Slayt 5 — Why the scoring unit matters

- Development split: two PEM blocks occupy 89 positive lines
- All three tools found both blocks
- Header-only reporting can look worse under line-level scoring
- Added separate PEM-block and non-PEM views
- Evaluation split has no annotated PEM blocks

Additional diagnostic findings:
- 77 of 86 held-out false positives come from one repository
- 67 false positives are triggered by the quoted-assignment rule
- Positive annotated-line share: 32.5% development vs 3.3% held-out

Ek konuşma: “Hatalar eşit dağılmıyor: yanlış alarmların yaklaşık %89,5’i tek repoda.
Pozitif ve negatif örnek bileşimi de değişiyor. Bu nedenle düşüşü tek başına overfitting diye açıklamıyorum.
67 yanlış alarmı atama kuralı tetikliyor; bu tetikleyici bilgisi her örneğin semantik kök nedeninin kanıtı değildir.”

Konuşma: “Bir uzun anahtarı çok sayıda sır gibi saymak yanıltıcı olabiliyor.
Bu nedenle satır ve anahtar bloğu bazındaki sonuçları ayırdım.
Bu ek ölçüm tam karakter veya credential span değerlendirmesi değildir.”

## Slayt 6 — AI-generated code experiment

- Groq / openai/gpt-oss-20b; 5 tasks × 3 independent requests
- 15 code outputs retained with prompts, settings, timestamps and hashes
- Labels prepared before scanner outputs; single assistant reviewer
- Fixed example credentials: 5 annotated lines in 4 files
- SecretGuard and detect-secrets: 1/5 lines; Gitleaks: 0/5
- Main miss: passwords stored under user names in dictionaries

Label sensitivity (post-hoc; original labels preserved):

| Positive-label policy | SecretGuard filtered | Gitleaks | detect-secrets |
|---|---:|---:|---:|
| Original fixed example credentials | 1/5 | 0/5 | 1/5 |
| Include operational placeholder signing keys | 2/8 | 0/8 | 4/8 |
| Exclude ambiguous database example | 0/4 | 0/4 | 0/4 |

Ek konuşma: “Yer tutucu biçimli bir anahtarın doğrudan kullanılması da risk oluşturabiliyor.
Bu yüzden etiket kararının etkisini ayrı hesapladım. Sonuç etiket politikasına duyarlı;
bu tablo yeni bir bağımsız deney değil, mevcut sonuçların duyarlılık analizi.”

Konuşma: “Üretilen değerlerin gerçek hesaplara ait olduğunu söylemiyorum.
Yer tutucuları, doğrudan kullanılan sabit değerleri ve dış kaynak okumalarını ayırdım.
Örneğin kullanıcı sözlüğündeki değerlerin parola olduğunu mevcut kurallar anlayamıyor.
Etiketler tek asistan incelemesine dayanıyor ve örneklem yalnız 15 çıktı; genelleme yapmıyorum.”

## Slayt 7 — Lessons and remaining work

- Working prototype and feedback-driven experiments completed
- Detection quality depends on context, thresholds and scoring choices
- More entropy candidates do not automatically mean better results
- Remaining: UI/export verification, Git version history and final report
- Preserve frozen evaluation results; any future tuning needs a new evaluation claim

Konuşma: “Çalışan uygulamayı ve deney altyapısını tamamladım. Kalan aşamada
arayüz doğrulamasını, sürüm kaydını ve raporu bitireceğim. Kuralları bu test sonuçlarına göre değiştirirsem
bu bölümü yeni sürüm için görülmemiş test olarak sunmayacağım.”

## İki dakikalık demo

1. Uygulamayı önceden aç: `python scripts/run_app.py`. İlk kurulum ve indirmeyi sunum sırasında yapma.
2. Klasör tara: hazır examples/demo, filtreli mod. Beklenti: 1 dosya, 1 bulgu, 0 atlanan kayıt.
3. sample.py satır 2, maskeli değer ve açıklamayı göster. JSON/CSV indirme düğmelerini göster;
   indirme işlemini sunumdan önce bir kez gerçekten dene.
4. Araç karşılaştırması: bağımsız değerlendirme, yanlış alarm/kaçırma dengesini anlat.
5. Geliştirme bölümüne geç: PEM blokları; üç aracın aynı iki bloğu bulduğunu göster.
6. AI kodu deneyi: sabit aday kapsamı ve sözlük parolalarının kaçırılması bulgusunu göster.

## Muhtemel sorular

- “Hataların nedeni ne?” — Bağımsız FP'lerin 77/86'sı tek repoda; 67'sini atama kuralı tetikliyor.
  Veri bileşimi de farklı. Bunlar dağılım ve tetikleyici analizidir; her hata için kesin semantik neden iddiası kurmuyorum.
- “Yer tutucu da riskli değil mi?” — Evet. Doğrudan kullanılan JWT yer tutucu anahtarlarını da pozitif sayan
  alternatifte sonuçlar değişiyor; bunu duyarlılık tablosunda ayrıca gösteriyorum.

- “Niye başka araç yazdın?” — Amacım araçların yerini almak değil, yöntemleri uygulayıp etkilerini ölçmek.
- “Düşük test sonucu proje başarısız mı?” — Ürün doğruluğunun sınırlı olduğunu gösteriyor; bunu ölçmek,
  nedenlerini ve sınırlarını göstermek deneyin çıktısı. Yüksek başarı iddiası kurmuyorum.
- “Filtre hep işe yaradı mı?” — Hayır. Bazı gereksiz adayları eledi; bazı gerçek adayları da kaçırabilir.
  Bağımsız bölümde filtreli F1, regex modundan biraz düşük.
- “AI gerçek şifre mi sızdırdı?” — Hayır, böyle bir kanıt yok. Örnek/sabit değer ve güvensiz kullanım biçimleri gözlendi.
- “Precision neden bütün bulgulara ait değil?” — CredData'nın her satırı etiketli değil. Etiketsiz bulguları
  otomatik yanlış alarm saymak da doğru saymak da hatalı olur.
- “AI deneyinde neden F1 yok?” — Kodların tamamına kapsamlı negatif etiketleme yapılmadı; kategori bazlı kapsam raporladım.
- “Neden tüm CredData değil?” — Kontrollü ve tekrar üretilebilir küçük bir alt kümeyle çalıştım.
  Tam veri kopyasında ayrıca alt kümeyi etkilemeyen 6 eksik dosya var.

Kaynak dosyaları: results/heldout_comparison.json, results/heldout_supplementary.json,
results/tool_comparison.json, results/ai_comparison.json. Motor v0.2 kaynak hash'iyle kayıtlıdır.

## Demo hazırlık kontrolü — 17 Kasım

- Programatik demo doğrulandı: 1 okunan dosya, 1 maskeli bulgu, satır 2, 0 atlanan kayıt.
- JSON ve CSV içeriğinde örnek parola değerinin bulunmadığı doğrulandı.
- Altı CredData görünümü ve AI tablosunun veri yükleme/doğrulaması geçti.
- Dondurulmuş motor hash'i eşleşiyor. 32 arayüz dışı test geçti.
- Tarayıcıdan dosya indirme ve güncel ekranların görsel kontrolü henüz tam doğrulanmadı.
- Önceki otomatik AppTest süre sınırında sonuçlanmadı; yukarıdaki kontroller onun yerine geçti diye sunulmaz.
