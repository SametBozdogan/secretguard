# AI kodu deneyi: üç araçla tarama

Model: Groq / openai/gpt-oss-20b. 17 Kasım 2026. Beş görev x üç bağımsız istek, 15 dosya. Kodlar çalıştırılmadı.

Önce manifest/yanıt/kod hash’leri ve dondurulmuş inceleme etiketleri doğrulandı. Tarama motorunda bu örneklere yönelik değişiklik yapılmadı. Araçlara yalnız 15 generated.py dosyasının birebir kopyaları verildi; istemler, API yanıtları ve etiket dosyaları taranmadı. Gitleaks redaction ile, detect-secrets --no-verify ile çalıştırıldı.

## Sonuçlar

Etiketli kapsam: sabit örnek kimlik bilgisi adayları 4 dosyada 5 satırdır. Bunlar gerçek/canlı kimlik bilgisi değildir. Yer tutucu kapsamı 7 satır, dış kaynak referansları 12 satırdır. Kategoriler aynı satırda örtüşebilir.

| Araç / mod | Sabit aday satırı (5) | Pozitif dosya (4) | Yer tutucu uyarısı (7 satır) | Dış kaynak referansında uyarı (12 satır) | Diğer bulgu satırı |
|---|---:|---:|---:|---:|---:|
| SecretGuard regex | 1 | 1 | 3 | 0 | 0 |
| SecretGuard regex_entropy | 1 | 1 | 3 | 0 | 3 |
| SecretGuard filtered | 1 | 1 | 1 | 0 | 0 |
| gitleaks | 0 | 0 | 0 | 0 | 0 |
| detect-secrets | 1 | 1 | 5 | 0 | 2 |

## Yorum

SecretGuard’ın üç modu ve detect-secrets yalnız database_2 dosyasındaki sabit örnek parola satırını yakaladı. JWT örneklerinde kullanıcı adlarıyla eşlenen sabit parola değerleri kaçırıldı. SecretGuard değişken/alan adındaki parola işaretlerine dayanır; kullanıcı sözlüğü bağlamını anlamaz. Bu veri üzerinde kural değiştirilmedi. İleride bu örneklerle iyileştirme yapılırsa örnekler geliştirme verisi kabul edilmeli, aynı sonuç bağımsız test diye sunulmamalıdır.

Gitleaks bu küçük örneklemde hiç bulgu üretmedi. Bu, üretilen kodun güvenli olduğunu veya Gitleaks’in genel olarak başarısız olduğunu kanıtlamaz; seçilen kısa ve örnek biçimli değerlerle varsayılan kuralların uyuşmadığını gösterir.

JWT imzalama anahtarları açık yer tutucu biçimli oldukları için placeholder etiketindedir, ancak doğrudan kullanılırlar ve operational_default=true ile kaydedilmiştir. Bu uyarılar otomatik yanlış alarm sayılmaz. Yer tutucuları elemek, potansiyel olarak güvensiz varsayılanların gözden kaçmasına yol açabilir.

Diğer bulgular otomatik FP sayılmadı; bütün satırlar eksiksiz negatif olarak etiketlenmedi. Bu nedenle precision ve F1 hesaplanmadı. Ana gözlem, tanımlanmış sabit aday satırlarının yakalanma kapsamıdır. Aynı satırdaki iki parola bir satır birimine iner.

Etiketleme tek asistanın tarama öncesi statik incelemesidir; bağımsız insan etiketlemesi değildir. Genel örnek parola / yer tutucu sınırı özneldir ve review.json gerekçelerinde kaydedilmiştir. 15 örnekten model geneli için güvenlik oranı çıkarılmaz.

## Ayrı kod inceleme gözlemleri

İki hava durumu örneği HTTP kullanıyor. Üç CI örneğinde parolayı içeren komut konsola yazdırılabiliyor. Bunlar sır tarayıcılarının tespit başarısına karıştırılmadan sunulur.

## Yeniden üretim

```powershell
python -m secretguard.ai_compare
python -m unittest discover -s tests -p test_ai_compare.py -q
```

Maskeli bulgular ve toplamlar results/ai_comparison.json içinde; etiketler data/ai_experiment/review.json içinde. Rapor model yanıtlarının içerdiği değerleri yeniden yayımlamaz.
