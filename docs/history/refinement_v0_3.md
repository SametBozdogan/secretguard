# v0.3: tespit kalitesini geliştirme

17 Kasım 2026. Amaç mevcut regex/entropi/filtre kapsamı içinde kaçırılan biçimleri
desteklemek ve bağlamdan kaynaklanan yanlış alarmları azaltmaktır. Önceki motor,
etiketler ve sonuçlar değiştirilmedi. Yeni test sonucuna göre motor tekrar ayarlanmadı.

## Somut değişiklikler

| Sorun | v0.3 değişikliği | Sınır / risk |
|---|---|---|
| `secret_name` gibi alanlar sır sanılıyor | Ad/tür/uzunluk/dosya gibi metadata son ekleri filtreleniyor | Yanlış adlandırılmış gerçek sırlar kaçabilir |
| JSON bağımlılık sürümleri ve XML key alanları alarm üretiyor | Biçime ve alan bağlamına göre filtre | Genel JSON sayısal parolaları elenmiyor |
| Tip belirtilmiş atama ve `PASS` alanı kaçıyor | Atama regex'i genişletildi | Bütün dil sözdizimleri desteklenmez |
| SQL/OpenSSL komutunda doğrudan parola kaçıyor | İki açık literal parola kalıbı eklendi | Bütün komut/SQL biçimleri desteklenmez |
| Kullanıcı sözlüğündeki parolalar kaçıyor | Python AST ile sözlük erişiminin parola girdisiyle doğrudan karşılaştırılması aranıyor | Tam kapsam/akış/alias analizi değildir; sırf `users` adı yeterli sayılmaz |
| `password` / `changeme` güvenli yer tutucu gibi eleniyor | Zayıf sabit varsayılanlar tekrar bulgu sayılıyor | Etiketli örnek parolalarda FP artabilir |

Test klasörleri, kısa parolalar ve bütün yorumlar topluca dışlanmadı.
Kod çalıştırılmaz. Bulgu nesneleri ve dışa aktarımlar ham sır değerini tutmaz.

## Geliştirme: aynı 10 repo / 261 dosya

| Filtreli mod | TP | FP | FN | F1 |
|---|---:|---:|---:|---:|
| v0.2 | 231 | 60 | 60 | %79,38 |
| v0.3 | 255 | 38 | 36 | %87,33 |

Bu veri kural geliştirmede kullanıldı; bağımsız başarı iddiası değildir.
Kaynak: `results/v0_3_development_comparison.json`.

## Yeni değerlendirme: aynı dosyalarda iki sürüm

Önceki 20 repodan farklı, repo kimliklerinin SHA-256 sırasındaki sonraki 10 repo seçildi.
Seçim tespit skoruna göre yapılmadı. Manifest, motor, ölçüm kodu ve araç hash'leri
değerlendirmeden önce kaydedildi. Önceki 20 repoyla birebir dosya kopyaları dışlanır;
yakın kopya denetimi yapılmadı. 736 dosya sunuldu; SecretGuard 734 okudu, 2 dosyayı
atladı. Atlanan dosyaların etiketleri paydada tutulur.

Ana karşılaştırma PEM dışı satırlardır. Çünkü bu bölümde 810 PEM etiketi 5.020 satırı
kapsıyor; bunların toplam satır metriğini baskılaması genel sır başarısını örtebilir.

| Araç / filtreli sürüm | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| SecretGuard v0.2 | 204 | 213 | 4555 | %48,92 | %4,29 | %7,88 |
| SecretGuard v0.3 | 218 | 232 | 4541 | %48,44 | %4,58 | %8,37 |
| Gitleaks | 4099 | 922 | 660 | %81,64 | %86,13 | %83,82 |
| detect-secrets | 195 | 110 | 4564 | %63,93 | %4,10 | %7,70 |

Yeni sürüm 14 ek pozitif satır buldu, fakat 19 ek etiketli yanlış alarm verdi.
Bu küçük F1 artışı, genel tespit kalitesi probleminin çözüldüğü anlamına gelmez.
Gitleaks bu bölümün PEM dışı pozitiflerinde açıkça daha fazla kapsam sağlıyor.
Geliştirme kazancının tamamı yeni repo bileşimine taşınmadı. Bu bölümdeki hatalar
ileride iyileştirmeye kaynak olursa bölüm artık o sürümün görülmemiş testi değildir.

Tüm satır F1: v0.2 %68,31; v0.3 %68,35. Bu yüksek görünen toplam, PEM satırlarından
belirgin etkilenir. İki sürüm de PEM bloklarında TP=807, FP=3, FN=0 üretti.
Metrikler sadece etiketli T/F satırlarına aittir. X/çelişkili etiketler hariçtir;
etiketsiz bulgular otomatik FP sayılmaz.

Kaynaklar: `experiments/creddata_v0_3_manifest.json`, `experiments/v0_3_freeze.json`,
`results/v0_3_fresh_comparison.json`, `experiments/frozen_v0_3_scanner.py`.

## Daha önce incelenmiş AI kodlarında yeniden ölçüm

Etiketler değişmedi; aynı 15 çıktı kullanıldı. Sabit aday içeren 4 dosyada 5 satır var.
Filtreli mod v0.2'de 1/5 satır, 1/4 dosya; v0.3'te 5/5 satır, 4/4 dosya buldu.
Dış kaynak referanslarında uyarı 0/12 kaldı. Yer tutucu uyarısı 1/7 kaldı.
Bu belirli hatanın giderildiğini gösterir; örnekler bilindiği için bağımsız AI başarısı
olarak sunulmaz. Negatiflerin tamamı etiketli olmadığı için precision/F1 üretilmez.

Kaynak: `results/ai_comparison_v0_3_0.json`. Orijinal `results/ai_comparison.json` korundu.

## Doğrulama

40 arayüz dışı test geçti; yeni regresyon çiftleri metadata/sır, bağımlılık sürümü/parola,
şablon/sabit değer, kullanıcı rol sözlüğü/parola sözlüğü ayrımını denetler.
Yeni sonuçlar arayüzde sürüm bilgisiyle ayrılır. v0.3 yeni karşılaştırma ve AI ekranları
gerçek tarayıcıda doğrulandı; iki CSV indirilip ayrıştırıldı ve kayıtlı sayılarla eşleşti.
Kayıt: `results/ui_checks/v0_3_check.json`. Otomatik Streamlit AppTest geçti diye sunulmaz.
