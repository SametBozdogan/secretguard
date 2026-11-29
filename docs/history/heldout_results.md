# Bağımsız CredData değerlendirmesi

17 Kasım 2026. SecretGuard v0.2 motoru ve kuralları değiştirilmeden, önceden ayrılmış 10 repo / 248 dosya kullanıldı. Motor, ölçüm kodu, manifest ve araç hash’leri taramadan önce experiments/heldout_freeze.json içinde kaydedildi. Motor kaynak kopyası experiments/frozen_v0_2_scanner.py olarak saklandı.

## Kapsam

41 yalnız T, 1.190 yalnız F, 14 X etiketli benzersiz dosya/satır var. X satırları ana metriklere dahil değil. PEM Private Key etiketli blok yok; bu nedenle PEM dışı sonuçlar tüm satır sonuçlarıyla aynıdır. PEM başarısı bu bölümde ölçülemez.

248 dosya tüm araçlara sunuldu. SecretGuard 247 dosyayı okudu; 1 dosyayı mevcut 1 MB sınırı nedeniyle atladı. Atlanan dosyanın etiketleri paydadan çıkarılmadı; oradaki T satırları bulunmamış sayılır. Diğer araçların iç filtreleri ayrıca farklı olabilir.

| Araç/mod | TP | FP | FN | Precision | Recall | F1 | Etiketsiz bulgu satırı |
|---|---:|---:|---:|---:|---:|---:|---:|
| SecretGuard regex | 21 | 84 | 20 | 20.00% | 51.22% | 28.77% | 19 |
| SecretGuard regex_entropy | 24 | 104 | 17 | 18.75% | 58.54% | 28.40% | 1124 |
| SecretGuard filtered | 21 | 86 | 20 | 19.63% | 51.22% | 28.38% | 44 |
| gitleaks | 7 | 0 | 34 | 100.00% | 17.07% | 29.17% | 0 |
| detect-secrets | 17 | 65 | 24 | 20.73% | 41.46% | 27.64% | 68 |

## Yorum

Geliştirme ve bağımsız bölümdeki sonuçlar belirgin biçimde farklı. Filtreli modun PEM dışı F1 değeri geliştirmede %70,30 iken bu bölümde %28,38. Bu, performansın yeni repo/örnek bileşiminde aynı düzeyde kalmadığını gösterir; tek başına belirli bir nedene veya yalnız overfitting’e kanıt değildir. Bölümler arasındaki dağılım farkı ve küçük pozitif örnek sayısı da önemlidir.

Gitleaks 7 doğru satır ve 0 etiketli yanlış alarm üretir, fakat 34 pozitif satırı kaçırır. %100 etiketli precision genel güvence değildir. SecretGuard filtreli daha fazla pozitif satır yakalar ama 86 etiketli yanlış alarm üretir. Hiçbir yaklaşım her ölçüde baskın değildir.

Entropi eklemek TP’yi 21’den 24’e çıkarırken yanlış alarmı regex modundaki 84 değerinden 104’e çıkarır. Filtreli modun TP değeri 21; FP değeri 86’dır. Filtre her ölçüyü iyileştirmemektedir. Etiketsiz bulgular otomatik FP sayılmadı.

## İşlem sonrası ölçüm düzeltmesi

Ek ölçümün ilk çalışması, benchmark’ın 1 MB nedeniyle atladığı dosyayı yeniden taradığı için tutarlılık kontrolünde durdu. Ek ölçüm kodu, kayıtlı skipped_files listesini aynen uygulayacak şekilde düzeltildi. Motor, eşikler, etiketler ve ana sonuçlar değişmedi; araçlar yeniden ayarlanmadı. Önceki ek ölçüm kodu experiments/frozen_supplement_before_skipfix.py içinde korundu. Güncel ek sonuç kendi kod hash’ini kaydeder. Ana ve ek satır skorlarının birebir eşitliği tekrar doğrulandı.

## Sonuçların kullanımı

Bu sonuçlar mevcut dondurulmuş sürümün ayrılmış bölümdeki değerlendirmesidir. Bundan sonra bu örneklerle kural değiştirilirse aynı bölüm yeni sürüm için görülmemiş test sayılamaz. 10 repo ve 41 pozitif satır tüm kaynak kodlarına genellenemez. Tam credential/span değerlendirmesi değildir.

Ana sonuç: results/heldout_comparison.json. Ek sonuç: results/heldout_supplementary.json. Önceki geliştirme raporları korunur. Bağımsız sonucu tekrar yazmak heldout komutunda engellenmiştir.
