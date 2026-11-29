# CredData ilk geliştirme ölçümü

Tarih: 15 Kasım 2026. SecretGuard v0.1.0, mevcut ilk kurallar ve entropi eşiğiyle ölçüldü.
Bu tablo geliştirme başlangıç çizgisidir; final test başarısı veya mevcut araçlara üstünlük iddiası değildir.

## Veri kontrolü

- CredData revizyonu: `01e3d135a90f46c9a7965683b24a05d12e136b33`.
- Kopyada 11.559 dosya, yaklaşık 1,019 GB (lisanslar dahil) bulundu.
- 67.896 metadata kaydı: T=15.753, F=48.061, X=4.082. Bunlar benzersiz satır sayısı değildir.
- Metadata 11.030 farklı dosyaya referans veriyor; 6 dosya kopyada eksik.
- Eksik dosyalar sabit sıralamayla seçilen 20 repoda bulunmuyor; seçim sonuçlara göre değiştirilmedi.
- İlk 10 repo: 261 geliştirme dosyası. Sonraki 10 repo: 248 değerlendirme dosyası.
- İki bölüm arasında birebir aynı dosya içeriği bulunmadı. Bu kontrol yakın kopyaları tespit etmez.
- Seçilen dosya/metadata hash'leri ve bulunan lisans dosyalarının yolları manifestte saklandı.
- `262e8107` reposunda toplanmış lisans dosyası yok; kaynak dosyaları yeniden dağıtmadan önce lisansı doğrulanmalı.
- Değerlendirme bölümünde yalnız dosya hash/boyut kontrolü yapıldı; tespit veya başarı ölçümü yapılmadı.

## Ölçüm

Geliştirme bölümünün 261 dosyasının tamamı okunabildi; dosya atlanmadı.
Ölçüm birimi benzersiz dosya/satır çiftidir. Etiketli kapsamda 291 pozitif ve 605 negatif satır var.
88 X satırı ve 1 çelişkili etiketli satır ana metriklerden çıkarıldı.

| Yöntem | TP | FP | FN | Precision (etiketli) | Recall (etiketli) | F1 (etiketli) | Etiketsiz bulgu satırı |
|---|---:|---:|---:|---:|---:|---:|---:|
| Regex | 94 | 38 | 197 | %71,21 | %32,30 | %44,44 | 4 |
| Regex + entropi | 101 | 40 | 190 | %71,63 | %34,71 | %46,76 | 4.747 |
| Regex + entropi + filtre | 101 | 36 | 190 | %73,72 | %34,71 | %47,20 | 4.740 |

## Yorum ve sonraki geliştirme

Entropi bu alt kümede 7 ek pozitif satırı buldu. Aynı zamanda çok sayıda etiketsiz satırı işaretledi.
Bu satırlar otomatik yanlış pozitif kabul edilemez; ancak arayüzde oluşturacakları inceleme yükü gizlenmemeli.
%73,72 precision yalnız T/F etiketli satırlar için geçerlidir; tüm bulguların %73,72'sinin doğru olduğu anlamına gelmez.
Filtre 4 etiketli yanlış alarmı kaldırdı; bu alt kümede TP sayısını değiştirmedi.
190 pozitif satır hâlâ kaçırılıyor. Tırnaksız yapılandırmalar ve çok satırlı anahtarlar ilk motorun bilinen eksikleridir;
hangi kaçırmalara ne kadar katkıları olduğu ayrıca incelenmeden sayısal neden iddiası kurulamaz.

Sıradaki işler: geliştirme verisinde kaçırılan örneklerin kategorilerini incelemek,
entropi adaylarını bağlamla daraltmak, ardından aynı dosyalarda mevcut araçlarla karşılaştırmak.
Değerlendirme dosyaları bu kararlar için kullanılmayacak.

## Yeniden üretim

```powershell
python -m unittest discover -s tests -v
python -m secretguard.benchmark development
```

Makine tarafından okunabilir sonuçlar `results/development_baseline.json`;
manifest `experiments/creddata_manifest.json` içinde bulunur.
Sonuç dosyası kullanılan manifestin ve tarama motorunun SHA-256 değerini içerir.
Dosyalarda ham sır değerleri veya kaynak satırları bulunmaz.
