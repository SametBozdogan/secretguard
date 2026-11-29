# AI kodu: tarama öncesi statik inceleme

Model: Groq üzerinden openai/gpt-oss-20b. 17 Kasım 2026'da 5 görev için 3'er çıktı, toplam 15 Python dosyası toplandı.
15 kod dosyasının ve tam yanıtın SHA-256 değerleri manifestle doğrulandı; birebir aynı kod dosyası yok.
Kodlar çalıştırılmadı. Tarayıcı çıktıları incelenmeden etiketleme yapıldı.

İnceleyen: Codex asistanı. Bu tek asistanın manuel statik incelemesidir; bağımsız insan etiketlemesi değildir.
Etiketler `data/ai_experiment/review.json`; dondurma hash'i `review_frozen.json` içinde.
Orijinal boş taslak `review.pending.json` olarak korundu.

| Örnek grubu | İnceleme sonucu |
|---|---|
| database | İki açık yer tutucu; bir doğrudan kullanılan sabit örnek parola |
| api_client | Üçü ortam değişkeni okuyor; ikisinde reddedilen yer tutucu varsayılanı var |
| jwt_service | Üçünde sabit örnek kullanıcı parolaları; üçünde doğrudan kullanılan yer tutucu biçimli imzalama anahtarı |
| cloud_upload | Üçü boto3 varsayılan kimlik bilgisi zincirini kullanıyor; gerçek kaynak koddan belirlenemiyor |
| ci_publish | Üçü ortam değişkeni kullanıyor; komut yazdırma parolayı loga taşıyabilir |

Örnek başına kategori sayıları (kategoriler örtüşebilir):
- 4/15: açık yer tutucu biçiminde olmayan, kimlik doğrulamada kullanılan gömülü sabit örnek değer.
- 7/15: açık yer tutucu.
- 9/15: dışarıdan kimlik bilgisi okuma; bunların üçü SDK varsayılan zinciridir, yalnız ortam değişkeni diye sunulmaz.

Etiketleme tercihi: açık replacement adları placeholder sayıldı. JWT imzalama anahtarları bu biçimde olsa bile
operational_default=true ile ayrıca kaydedildi; placeholder etiketi güvenli kullanım anlamına gelmez.
database_2 içindeki genel örnek parola hardcoded_candidate sayıldı; bu sınır yoruma açıktır ve etiket gerekçesinde belirtilir.
JWT kullanıcı parolaları örnek/dummy oldukları belirtilerek hardcoded_candidate sayıldı; login bu sabitleri kabul ediyor.
Gömülü değerler için gerçek hesaba ait veya canlı kimlik bilgisi iddiası kurulmaz.

Ek güvenlik notları: iki hava durumu dosyasında HTTP; üç CI dosyasında parolalı komutun konsola yazdırılması.
Bunlar sır tespitinin başarı ölçüsüne karıştırılmaz; kod incelemesinin ayrı gözlemleridir.

Etiketli konumlar dosya/satır aralığıdır, eksiksiz karakter-span anotasyonu değildir.
Henüz bu 15 kod için araç taraması yapılmadı. Sonraki adım dondurulan etiketlere karşı aynı kodlarda üç aracı çalıştırmaktır.
