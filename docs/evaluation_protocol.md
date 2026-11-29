# Değerlendirme protokolü - taslak v0.1

## Kaynak incelemesi (15 Kasım 2026)

Birincil kaynak: https://github.com/Samsung/CredData

CredData meta/*.csv etiketleri ile download_data.py üzerinden oluşturulan veri dosyalarını ayırır.
FilePath, LineStart/LineEnd ve ValueStart/ValueEnd konumları eşleştirmeye yarar.
T gerçek kimlik bilgisine benzeyen değer; F yanlış pozitif; X belirsiz/diğer, örnek veya yer tutucu durumudur.
T etiketi bir değerin çalışır durumda olduğunun kanıtı değildir.
Değerler ve yollar araştırma için obfuscation işleminden geçirilmiştir.
README veri hazırlamada Linux gerektirir; sonuç dosyaları Windows'ta kullanılabilir.
Depo lisansı Apache-2.0; toplanan dosyalar kaynak projenin lisansını korur.
Kaynak dosyaları yeniden dağıtmadan önce ilgili lisansları saklamak gerekir.

İlk indirme girişiminde bu ortamın GitHub API erişimi DNS hatasıyla başarısız oldu.
Kullanıcı depoyu indirip Ubuntu/WSL içinde resmi betikle hazırladı ve data klasörünü projeye kopyaladı.
Kullanılan revizyon: `01e3d135a90f46c9a7965683b24a05d12e136b33`.
Yerel metadata denetimi 11.030 referans dosyasından 6'sının kopyada olmadığını gösterdi.
Bu eksikler seçilen ilk 20 repoyu etkilemiyor; tam veri seti için eksik dosyalar çözülmeden tam kapsam iddiası kurulmaz.
Repo ve dosya hash'leri `experiments/creddata_manifest.json` içinde sabitlendi.

## Veri seçimi ve sızıntıyı önleme

1. CredData commit kimliğini sabitle; metadata ve dosyaların aynı revizyona ait olduğunu doğrula.
2. Seçimi tespit sonuçlarından bağımsız, repo kimliğinin SHA-256 sırasına göre yap.
3. İlk hedef 20 repo: ilk 10 geliştirme, sonraki 10 değerlendirme; boyut ve sınıf dağılımını raporla.
   Bu sayı sonuçları görmeden, yalnızca çalışma maliyeti nedeniyle değiştirilebilir ve kaydedilir.
4. Aynı dosya içeriğinin SHA-256 değeri iki bölümde de varsa çakışmayı gider ve kaydet.
5. Manifestte seed/sıralama, commit, repo ve dosya kimlikleri, dosya hash'leri ve lisansları tut.
6. Eşikleri sadece geliştirme bölümünde belirle; değerlendirmeden önce ayarları dondur.
7. Kendi sahte örneklerimiz birim testidir; bağımsız benchmark olarak sunulmaz.

## Ortak ölçüm birimi

İlk karşılaştırma birimi benzersiz (dosya, satır) çiftidir. Bu bir credential/span metriği değildir:
aynı satırdaki birden fazla sır tek birime iner. Çok satırlı etiketler satırlara açılır;
çok satırlı araç bulguları da aynı kuralla satırlara açılmalıdır.
Tekrarlı kayıtlar tekilleştirilir. Aynı satırda çelişen etiketler ana ölçümden çıkarılır ve sayılır.
Yalnız T -> pozitif, yalnız F -> negatif. X ve etiketsiz satırlar ana ölçüm dışında ayrı raporlanır.
X'i negatif kabul eden ek analiz istenirse açıkça ayrı tablo oluşturulur.
Etiketsiz bulgular otomatik FP sayılmaz; bunların sayısı ve gerekirse elle incelemesi gösterilir.
Ana precision yalnız etiketli T/F kapsamına aittir; tüm dosyalara genellenmez.

- TP: T satırında en az bir bulgu.
- FN: T satırında bulgu yok.
- FP: F satırında en az bir bulgu.
- Precision = TP / (TP + FP); Recall = TP / (TP + FN).
- F1 = 2*TP / (2*TP + FP + FN).
- Payda sıfırsa metrik null/hesaplanamadı; otomatik 0 veya 1 verme.

Eksik veri dosyaları ile okunamayan/atlanan dosyalar ve kapsama oranı ayrıca raporlanır.
Eksik dosyalarla ölçüm final sonuç olarak sunulmaz. Araçların farklı atlama davranışları görünür tutulur.

## Karşılaştırma

SecretGuard'ın üç modu, Gitleaks ve detect-secrets aynı fiziksel dosya listesi üzerinde çalışır.
Git geçmişi taranmaz; dosya taraması kullanılır. Araç sürümü, komut, ayar ve süre kaydedilir.
Harici araçların varsayılanları başlangıç çizgisidir; özel ayarlı sonuçlar ayrı gösterilir.
Canlı doğrulama/ağ sorguları kapalı tutulur. Raporlarda ham değerler bulunmaz.

Araç kaynakları:
- https://github.com/gitleaks/gitleaks
- https://github.com/Yelp/detect-secrets

## AI tarafından üretilen kod

Başlangıç tasarımı: 5 görev, her biri 3 bağımsız üretim (15 örnek).
Model/sürüm, tarih, tam istem, üretim ayarları ve çıktı saklanır; gerçek hesap bilgisi gönderilmez.
Görev örnekleri: veritabanı bağlantısı, API istemcisi, JWT servisi, bulut dosya yükleme, CI yapılandırması.
İstemler sır gömmeyi özellikle talep etmez; doğal kod üretim davranışını inceler.
Elle etiketler araç çıktısına bakmadan hazırlanır: gömülü uydurma değer, açık yer tutucu,
ortam değişkeni/gizli bilgi yöneticisi kullanımı, sır içermeyen kod.
Uydurulmuş sabit parola, gerçek bir hesabın sızdırıldığını kanıtlamaz.
Örneklem küçük olduğu için model geneline yönelik sıklık iddiası kurulmaz.
