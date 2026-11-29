# Hata analizi ve etiket duyarlılığı

Bu analiz dondurulmuş sonuçlar görüldükten sonra yapıldı. Motor, eşikler, orijinal etiketler ve ana sonuçlar değiştirilmedi.
Geliştirme/bağımsız bölüm için filtreli mod tekrar üretildi; TP/FP/FN/TN ve metrikler kaydedilmiş sonuçlarla eşleşti.
Tek tek hata konumları `results/error_analysis.json` içinde, ham değerler olmadan saklandı.

## 86 yanlış alarm nereden geliyor?

| Tetikleyen kural grubu | Geliştirme FP | Bağımsız FP |
|---|---:|---:|
| Tırnaklı sır ataması (assignment) | 38 | 67 |
| Tırnaksız yapılandırma ataması | 9 | 10 |
| Genel key + entropi | 10 | 5 |
| Atama + entropi aynı konumda | 3 | 0 |
| URL parolası | 0 | 2 |
| Yalnız bağlamlı entropi | 0 | 2 |
| Toplam | 60 | 86 |

Gruplar ayrık, benzersiz dosya/satır birimleridir. Bu tablo hangi kuralın tetiklendiğini kanıtlar;
her uyarının semantik olarak neden yanlış olduğunu tek başına açıklamaz.
Bağımsız yanlış alarmların 53'ü metadata'da Secret, 10'u Key, 10'u Auth kategorisinde.
Kategori adları pozitiflik kararı değildir: burada bu satırların GroundTruth etiketi F'dir.

**Yoğunlaşma:** 86 FP'nin 77'si (%89,5) tek repo (`fd501154`) içinde.
Bu repo, 1.190 etiketli negatif satırın 881'ini de içeriyor.
Ana sonuçtan bu repo çıkarılmadı. Yalnız tanı amaçlı çıkarma hesabında filtreli mod TP=16, FP=9, FN=19,
precision=%64, recall=%45,71, F1=%53,33 olur. Bu alternatif ana başarı sonucu değildir.
Repo bileşimi sonucu belirgin etkilediğinden bütün kaynak kodlarına genelleme yapılamaz.

## Neden geliştirmede daha iyi görünüyordu?

- Geliştirme: 291 pozitif / 896 yalnız T-F etiketli satır = %32,48.
- Bağımsız: 41 pozitif / 1.231 yalnız T-F etiketli satır = %3,33.
- Geliştirmede 89 pozitif satır iki PEM bloğuna aitti; bağımsız bölümde böyle blok yok.
- Bağımsız dosyalarda Go (110) ve Java (58), geliştirmede JavaScript (55), Python (36), Go (33) gibi farklı bileşimler var.
  Bunlar dosya uzantılarıdır; dil ayrıştırıcısıyla doğrulanmış dil sınıfları değildir.
- Negatif örnekler ve FP'ler aynı repoda yoğunlaşıyor.

Bu veriler dağılım farkını gösterir; yalnız overfitting veya yalnız dil farkı nedendir diye kesin çıkarım yapılamaz.
Motorun gerçek bağlamı ayrıştırmadan ad/kalıp kullanması bilinen bir sınırlılıktır.

## Kaçırılan 20 pozitif satır

Metadata kategori birleşimlerine göre: Password 6, UUID 5, Google Multi 4; BASE64 Private Key,
Token:UUID, SQL Password, API:Anthropic API Key:Key ve Key kategorilerinde birer satır.
Toplam 20. Bu liste kaçırmaların nerede olduğunu gösterir; tam kök neden ataması değildir.
Mevcut motor yalnız sınırlı sağlayıcı kalıpları, sınırlı atama biçimleri ve PEM blokları destekler.
Bir dosya boyut sınırından atlandı; ancak bu çalışmada 20 FN'nin hiçbiri atlanan dosyada değil.

## AI etiketlerini değiştirince ne oluyor?

Orijinal etiketler aynen korundu. Aşağıdaki alternatifler sonradan yapılan duyarlılık analizidir;
insan doğrulaması veya yeni bağımsız deney değildir.

| Etiketleme yaklaşımı | SecretGuard filtreli | Gitleaks | detect-secrets |
|---|---:|---:|---:|
| Orijinal sabit aday satırları | 1/5 | 0/5 | 1/5 |
| Doğrudan kullanılan 3 JWT yer tutucu anahtarını da pozitif say | 2/8 | 0/8 | 4/8 |
| Tartışmalı database_2 örnek parolasını belirsiz say | 0/4 | 0/4 | 0/4 |

Sonuç, örnek parola/yer tutucu kararına duyarlı. Özellikle placeholder etiketi güvenli kullanım anlamına gelmez.
Bu yüzden yalnız tek bir oran seçip genel başarı gibi sunmak doğru olmaz.
Makine çıktısı: `results/ai_label_sensitivity.json`.

## Etiketleme yönteminin raporlanması

Etiketler tarama sonuçları görülmeden asistanın statik incelemesiyle hazırlandı.
Ayrı insan onayı iş akışı kullanılmıyor. Karar kuralları, tartışmalı örnekler ve yukarıdaki
duyarlılık analiziyle etiket tercihinin etkisi açıklanıyor. Orijinal etiketler ve sonuçlar korunuyor.

## Sunumda söyleyebileceğimiz

“Yeni repolarda performans düştü. Hataları inceleyince FP'lerin %89,5'inin tek repoda toplandığını
ve pozitif/negatif bileşimin ciddi biçimde değiştiğini gördüm. AI etiketlerinde de yer tutucu kararının
sonuca etkisini ayrı hesapladım. Bu analizler iyileştirme yönü gösteriyor; dondurulmuş test sonucunu değiştirmedim.”
