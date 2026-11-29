# SecretGuard v0.2 geliştirme adımı

## Bulgulara dayalı değişiklikler

v0.1'in kaçırdığı geliştirme etiketlerinde 89 pozitif satır PEM özel anahtar blokları içindeydi.
Diğer örnekler arasında tırnaksız yapılandırmalar ve URL içindeki parolalar vardı.
Kaynak değerleri raporlara yazılmadan kategori ve biçim incelemesi yapıldı.

Eklenen destek:
- PEM private-key bloğu: tek bulgu, başlangıç/bitiş satırları ve maskelenmiş değer.
- .env/YAML/INI/CONF/benzeri dosyalarda tırnaksız atamalar; kod fonksiyon çağrıları doğrudan parola sayılmaz.
- URL userinfo içindeki parola ve kaçışlı tırnak içeren atamalar.
- Genel `key` alanlarına yalnız B/C modlarında minimum uzunluk 16 ve minimum entropi 3,5 ile aday tespiti.
- C modunda genel entropi bulguları için yakınındaki sırla ilgili ad/bağlam koşulu.

Kurallar yalnız geliştirme dosyaları incelenerek değiştirildi; bu değerler final test sonucu değildir.
İlk motorun kaynağı `experiments/scanner_v0_1.py`, ilk sonuçları `results/development_baseline.json` içinde korundu.
Güncel kesin sonuçlar `results/development_v0_2.json` içindedir.

## Filtreli modun ilk sürümle karşılaştırılması

| Ölçü | v0.1 | v0.2 |
|---|---:|---:|
| TP: doğru bulunan pozitif satır | 101 | 231 |
| FP: F etiketli bulgu satırı | 36 | 60 |
| FN: kaçırılan pozitif satır | 190 | 60 |
| Precision, yalnız etiketli T/F | %73,72 | %79,38 |
| Recall, yalnız etiketli T/F | %34,71 | %79,38 |
| F1, yalnız etiketli T/F | %47,20 | %79,38 |
| Etiketsiz bulgu satırı | 4.740 | 22 |

Tespit kapsamı genişlerken etiketli yanlış alarm sayısı da arttı. Etiketsiz bulgular yanlış alarm diye sayılmadı.
Context filtresi bazı gerçek sırları da kaçırabilir; bu yüzden üç modun ayrı raporları korunur.
Değerlendirme setinde henüz tespit çalıştırılmadı.

## Çok satırlı bulguların yorumlanması

Ölçüm birimi satır olduğu için uzun bir özel anahtarın yakalanması çok sayıda TP satırı sağlayabilir.
Bu kazanım, aynı sayıda bağımsız parolanın yakalandığı anlamına gelmez.
Harici araçların verdiği başlangıç/bitiş satırlarını aynen kullanıyoruz.
Yalnız anahtar başlığını bildiren araç tüm blok satırlarında başarılı sayılmaz; bu raporlama farkı
özellikle detect-secrets karşılaştırmasında dikkate alınmalıdır. İleride credential/blok bazlı ek ölçüm gerekir.

## Harici araç karşılaştırması

Windows PowerShell, proje dizini:

```powershell
python scripts/run_comparison.py
```

Kurulum proje .venv/.tools dizinlerinde yapılır; sistem geneline araç kurmaz.
Gitleaks 8.30.1 ve detect-secrets 1.5.0 sabitlenmiştir; Python bağımlılık dökümü .tools altında kaydedilir.
Resmi Gitleaks ZIP'inin checksum kontrolü başarısız olursa çalıştırma durur.
Çalıştırıcı yalnız 261 geliştirme dosyasını ayrı geçici klasörde sunar; metadata/lisans dosyaları tarama girdisi değildir.
Harici raporların değer ve hash alanları kalıcı çıktıdan çıkarılır. Gitleaks'te redaction,
detect-secrets'te --no-verify kullanılır. Araç çıktıları konsola ham olarak basılmaz.
Gitleaks konfigürasyonunu dışarıdan değiştirebilen ortam değişkenleri temizlenir.
Geçici klasör ve ham ara raporlar işlem sonunda kaldırılır.

Çıktı `results/tool_comparison.json`: durum, sürüm, komut ayarları, süre, skorlar ve maskeli bulgular.
Araçların iç filtreleri bazı dosya/içerikleri kendi kararlarıyla atlayabilir; aynı dosyaların sunulması,
her baytın tüm araçlarca incelendiğini garanti etmez.
Eksik araç/çalıştırma hatası açıkça raporlanır ve karşılaştırma `incomplete` kalır.

Bu oturumda Python paket kurulumu başarısız oldu; harici araç sonuçları henüz üretilmedi.
Eksik araç senaryosu ve çıktı dönüştürücüleri yerel testlerde kontrol edildi; gerçek araçla uçtan uca koşu bekliyor.

Birincil araç belgeleri:
- https://github.com/gitleaks/gitleaks
- https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1
- https://pypi.org/project/detect-secrets/1.5.0/
