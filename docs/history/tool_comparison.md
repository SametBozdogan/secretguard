# Geliştirme verisinde araç karşılaştırması

15 Kasım 2026. Kaynak: `results/tool_comparison.json`.
261 ortak dosya, 10 geliştirme reposu; 291 yalnız T ve 605 yalnız F etiketli satır.
88 X satırı ve 1 çelişkili satır ana metriklere dahil değildir.
Manifest, motor, karşılaştırma ve ölçüm kodunun hash'leri sonuç dosyasıyla doğrulandı.
Değerlendirme bölümü taranmadı.

| Araç/mod | TP | FP | FN | Precision | Recall | F1 | Etiketsiz bulgu satırı |
|---|---:|---:|---:|---:|---:|---:|---:|
| SecretGuard v0.2 regex | 229 | 54 | 62 | %80,92 | %78,69 | %79,79 | 17 |
| SecretGuard v0.2 regex + entropi | 234 | 66 | 57 | %78,00 | %80,41 | %79,19 | 4.760 |
| SecretGuard v0.2 filtreli | 231 | 60 | 60 | %79,38 | %79,38 | %79,38 | 22 |
| Gitleaks 8.30.1 | 103 | 3 | 188 | %97,17 | %35,40 | %51,89 | 0 |
| detect-secrets 1.5.0 | 134 | 17 | 157 | %88,74 | %46,05 | %60,63 | 1.614 |

Precision/recall/F1 yalnız etiketli T/F satırları kapsar; tüm bulgulara genellenemez.
Etiketsiz bulgular doğru veya yanlış diye otomatik etiketlenmedi.

## Yorum

Gitleaks bu alt kümede daha az yanlış alarm üretiyor, fakat daha fazla pozitif satırı kaçırıyor.
SecretGuard daha fazla pozitif satır buluyor; daha fazla etiketli yanlış alarm da üretiyor.
SecretGuard'ın regex modu bu ölçümde filtreli moddan biraz daha yüksek F1 aldı.
Dolayısıyla filtre eklemenin her ölçüyü iyileştirdiği iddia edilmemeli.
Entropi tek başına geniş uygulanınca çok sayıda etiketsiz bulgu oluşturuyor.

## Sınırlar

SecretGuard bu geliştirme örneklerine bakılarak iyileştirildi; harici araçlar varsayılan kurallarıyla çalıştı.
Bu tabloda daha yüksek F1 almak, bağımsız veride veya genel kullanımda daha iyi olduğunu kanıtlamaz.
Uzun PEM bloğu birden fazla TP satırı sayılır. Araçların yalnız başlığı veya tüm bloğu raporlaması
sonucu etkiler. Finalden önce credential/blok bazlı ek ölçüm ve PEM dışı ayrı sonuç gerekir.
Araçlar aynı dosyaları aldı, ancak iç filtreleri farklı olabilir.
Gitleaks: dosya taraması, %100 redaction; detect-secrets: --all-files --no-verify.
Süreler tek koşuya aittir; performans üstünlüğü iddiası kurulmaz.

## Sonraki aşama

1. Credential/blok bazlı ek değerlendirmeyi ve PEM dışı tabloyu ekle.
2. Çalışan tarama motorunu Streamlit arayüzüne bağla.
3. AI kodu deneyini gerçekleştir ve elle etiketle.
4. Kurallar dondurulunca ayrılmış değerlendirme bölümünde son karşılaştırmayı yap.

## Ek ölçüm tamamlandı

[PEM blok ve PEM dışı sonuçları](supplementary_comparison.md) önceki satır tablosuyla birlikte okuyun. Üç araç da 2 etiketli PEM bloğunu buldu; PEM dışı F1 sıralaması değişti.
