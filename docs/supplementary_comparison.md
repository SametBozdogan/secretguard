# Ek karşılaştırma: PEM blokları ve PEM dışı satırlar

15 Kasım 2026. Aynı 261 geliştirme dosyası ve aynı motor sürümü kullanıldı. Önceki sonuçlar değiştirilmedi. Harici araçların kaydedilmiş maskeli bulguları yeniden puanlandı; SecretGuard çıktısı yeniden üretilerek eski ölçümle eşitliği doğrulandı. Manifest, veri dosyaları ve metadata hash kontrolleri geçti.

## Yöntem

Metadata içindeki benzersiz PEM Private Key satır aralığı tek bloktur. Bloğun herhangi bir satırına denk gelen tespit o bloğu bulmuş sayılır; bu konum bazlı ölçüm anahtarın ayrıştırıldığını kanıtlamaz. Tekrarlı blok kayıtları birleştirilir, çelişkili etiketler dışlanır, farklı ama örtüşen blok aralıklarında işlem durur. PEM dışındaki birim dosya/satır olarak kalır: bu tam bir credential/span değerlendirmesi değildir.

## PEM blokları

Etiketli 89 pozitif satır yalnız 2 özel anahtar bloğuna aittir. Üç araç da bu iki bloğu buldu. Bu küçük örneklemde negatif PEM bloğu bulunmadığından PEM precision sonucu genellenemez.

## PEM dışı sonuçlar

202 pozitif ve 605 negatif etiketli satır. X, çelişkili ve etiketsiz satırlar ana metriklerin dışındadır.

| Araç/mod | TP | FP | FN | Precision | Recall | F1 | Etiketsiz bulgu satırı |
|---|---:|---:|---:|---:|---:|---:|---:|
| SecretGuard regex | 140 | 54 | 62 | 72.16% | 69.31% | 70.71% | 17 |
| SecretGuard regex_entropy | 145 | 66 | 57 | 68.72% | 71.78% | 70.22% | 4760 |
| SecretGuard filtered | 142 | 60 | 60 | 70.30% | 70.30% | 70.30% | 22 |
| gitleaks | 14 | 3 | 188 | 82.35% | 6.93% | 12.79% | 0 |
| detect-secrets | 132 | 17 | 70 | 88.59% | 65.35% | 75.21% | 1614 |

## Yorum

PEM dışı etiketli satırlarda detect-secrets F1 değeri %75,21; SecretGuard filtreli F1 %70,30. SecretGuard filtreli 10 ek pozitif satır bulurken 43 ek yanlış alarm üretmektedir. detect-secrets ayrıca 1.614 etiketsiz satırı işaretler; bunlar elle incelenmeden yanlış alarm sayılamaz. SecretGuard filtrelide bu sayı 22’dir.

Gitleaks bu alt kümede az sayıda bulgu üretmektedir. Bu sonuç genel araç kalitesine değil, seçili geliştirme örnekleri ve varsayılan kurallara aittir. SecretGuard bu veriye bakılarak geliştirilmiştir; bağımsız değerlendirme yapılmamıştır.

PEM blokları tek birime indirgenip kalan satırlarla birleştirildiğinde F1: SecretGuard regex %71,00; regex+entropi %70,50; filtreli %70,59; Gitleaks %14,35; detect-secrets %75,49. Bu karma birim sonucu yalnız destekleyici analizdir.

Önceki satır tablosu saklanmalıdır; anahtar uzunluğunun skoru nasıl etkilediğini gösterir. Sunumda bu ek tabloyla birlikte yorumlanmalıdır.

## Yeniden üretim

```powershell
python -m secretguard.supplement
python -m unittest discover -s tests -q
```

Makine çıktısı: results/supplementary_comparison.json. Değerlendirme bölümünde tarama yapılmadı. Sonraki aşama Streamlit arayüzüdür.
