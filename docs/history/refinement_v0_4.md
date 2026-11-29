# v0.4: kaçırılan biçimleri genişletme

17 Kasım 2026. Regex, entropi ve filtre kapsamı korunarak tırnaksız metin
yapılandırmaları, kriptografik anahtar bağlamı ve HTTP kimlik bilgileri eklendi.
Yeni testten sonra kurallar değiştirilmedi. Ham değerler raporlanmaz; kod çalıştırılmaz.

## Neden önceki sürüm çok kaçırıyordu?

Önceki 736 dosyalı bölümde v0.3'ün kaçırdığı pozitif anotasyonların büyük kısmı tek
reponun kriptografik test girdilerindeydi. `.txt`/`.cnf` içindeki `Key = ...` ve
`SharedSecret = ...` değerleri tırnaksızdı. Eski motor bu uzantıları yapılandırma gibi
ele almıyordu; genel Key alanları da yalnız entropiyle değerlendiriliyordu.
Anotasyon kategorilerine göre kaçan kayıtlar arasında Key 3.436, Secret 887,
Bearer Authorization 70 ve Basic Authorization 20 vardı. Bunlar anotasyon kayıt
sayılarıdır; benzersiz satır metriğiyle karıştırılmaz.

Bu bölüm v0.4 geliştirmesinde açıkça yeniden kullanıldı. v0.3 için bağımsızdı,
v0.4 için geliştirme verisidir. Eski rapor ve motor kopyası korunur.

## Motor değişiklikleri

- `.txt`, `.cnf`, Markdown ve `.npmrc` dosyalarında tırnaksız atamalar desteklenir.
- Yakınında Cipher/Algorithm/KDF/MAC tanımı olan onaltılık Key alanları regex ile
  bulunur. Sabit anahtar ayarlama çağrıları da incelenir.
- Basic adaylarında Base64 çözümlenip boş olmayan kullanıcı/parola ayrımı aranır.
- Bearer başlığındaki sabit değer bulunur; yalnız `"Bearer " + runtime_value`
  biçimi sabit kimlik bilgisi sayılmaz.
- Üç parçalı JWT adaylarında başlık/yük JSON nesnesi ve alg alanı kontrol edilir.
  Bu, imza, geçerlilik, son kullanma tarihi veya canlı hesap doğrulaması değildir.
- PEM bloğunun önündeki sembolik ad ile gerçek anahtar malzemesi ayrılır. Aynı
  dosyadaki bu ada yapılan referanslar filtreli modda ikinci sır sayılmaz.
- Filtreli mod, kriptografik hex adaylarında Shannon entropisi 3,0 altında olan
  tekrarlı örnekleri eler. Bu bir heuristiktir: düşük entropili gerçek zayıf anahtar
  kaçabilir. Kısa/zayıf parolalar ve test klasörleri topluca dışlanmaz.

Bağlam penceresi her yönde 8 satır, kriptografik hex uzunluğu 10–512 karakterdir.
Bunlar geliştirme tercihidir; tüm algoritma/key uzunluklarını kapsama iddiası yoktur.

## Geliştirme ölçümü

20 repo: ilk geliştirme 10 + daha önce gözlenen v0.3 değerlendirme 10.
Filtreli modda aynı genişletilmiş geliştirme verisi:

| Sürüm | TP | FP | FN | F1 |
|---|---:|---:|---:|---:|
| v0.3 | 5452 | 311 | 4577 | %69,05 |
| v0.4 | 9816 | 540 | 213 | %96,31 |

Bu sonuç test başarısı değildir. Kriptografik test girdileri ve PEM satırlarının
yoğunluğu toplamı etkiler. Geliştirme sonucundan genel kaynak kod başarısı çıkarılmaz.

## Yeni bağımsız değerlendirme

Önceki 30 repo dışlanarak SHA-256 repo kimliği sırasındaki sonraki 10 repo ayrıldı.
Sonuçlara bakarak repo değiştirilmedi. Önceki 30 repoyla birebir dosya kopyaları
dışlanır; yakın kopya denetimi yoktur. Motor ve ölçüm kodu testten önce hash ile
sabitlendi. İki sürüme ve iki harici araca aynı 172 dosya verildi. SecretGuard
172 dosyayı okudu, dosya atlamadı.

168 yalnız T, 386 yalnız F, 45 yalnız X ve 2 çelişkili etiketli benzersiz dosya/satır
vardır. X/çelişkili satırlar ana ölçüm dışındadır. Etiketli PEM bloğu yoktur;
PEM dışı ve tüm etiketli satır sonuçları aynıdır.

| Araç / mod | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| v0.3 regex | 46 | 39 | 122 | %54,12 | %27,38 | %36,36 |
| v0.3 regex + entropi | 69 | 50 | 99 | %57,98 | %41,07 | %48,08 |
| v0.3 filtreli | 59 | 37 | 109 | %61,46 | %35,12 | %44,70 |
| v0.4 regex | 58 | 42 | 110 | %58,00 | %34,52 | %43,28 |
| v0.4 regex + entropi | 81 | 53 | 87 | %60,45 | %48,21 | %53,64 |
| v0.4 filtreli | 71 | 40 | 97 | %63,96 | %42,26 | %50,90 |
| Gitleaks | 38 | 4 | 130 | %90,48 | %22,62 | %36,19 |
| detect-secrets | 16 | 7 | 152 | %69,57 | %9,52 | %16,75 |

Filtreli yeni sürüm 12 ek pozitif satır ve 3 ek etiketli yanlış alarm verdi.
Precision ve recall birlikte arttı. Entropili mod daha yüksek F1 verirken filtreli
mod daha az yanlış alarm üretiyor; filtre her metriği iyileştirmiyor.
Gitleaks burada daha yüksek precision sağlıyor. Bu örneklemdeki F1 sıralaması
araçların genel sıralaması değildir. Önceki 736 dosyalı bölümde Gitleaks'in PEM dışı
F1'i çok daha yüksekti; o sonucu gizlemiyoruz.

Önceki bölümün %8,37 sonucu ile buradaki %50,90 doğrudan sürüm artışı diye
karşılaştırılmaz: veriler farklıdır. Geçerli sürüm karşılaştırması aynı 172 dosyada
v0.3 %44,70 → v0.4 %50,90'dır.

Etiketsiz bulgular: v0.4 regex 69, entropili 412, filtreli 67. Bunlar otomatik FP
değildir. Sayılar makine raporunda ayrıca bulunur.

## AI yeniden ölçümü

Aynı, daha önce incelenmiş 15 çıktı kullanıldı; API'ye yeni istek yapılmadı.
v0.4 sabit aday kapsamı 5/5 satır ve 4/4 dosyada kaldı. Dış kaynak referanslarında
uyarı 0/12; filtreli yer tutucu uyarısı 1/7. Yeni bağımsız AI deneyi değildir.

## Kayıtlar ve doğrulama

- `experiments/creddata_v0_4_manifest.json`: geliştirme/yeni test seçimi ve dosya hash'leri.
- `experiments/v0_4_freeze.json`, `experiments/frozen_v0_4_scanner.py`: test öncesi sürüm.
- `results/v0_4_development_comparison.json`, `results/v0_4_fresh_comparison.json`.
- `results/ai_comparison_v0_4_0.json`: eski etiketlerle yeniden ölçüm.
- 47 arayüz dışı test geçti. Genel şablon/gerçek değer, PEM adı/anahtar,
  bozuk Basic, dinamik Bearer ve geçersiz JWT ayrımları denetlendi.
- Gerçek tarayıcıda v0.4 sürümü, yeni 172 dosyalı karşılaştırma tablosu/grafiği
  ve CSV indirmesi doğrulandı. İndirilen 8 satır ayrıştırıldı; filtreli 71/40/97
  ve F1 %50,90 değerleriyle eşleşti. Kayıt: `results/ui_checks/v0_4_check.json`.

Geliştirme ölçümü: `python -m secretguard.iteration_v04 development`.
Yeni test bir kez çalıştırıldı; mevcut sonuca tekrar yazma engellenir.
Bu bölüm daha sonra iyileştirmede kullanılırsa bağımsız test olarak tekrar sunulamaz.

Biçim kaynakları: [RFC 7617](https://www.rfc-editor.org/rfc/rfc7617),
[RFC 6750](https://www.rfc-editor.org/rfc/rfc6750),
[RFC 7519](https://www.rfc-editor.org/rfc/rfc7519).
