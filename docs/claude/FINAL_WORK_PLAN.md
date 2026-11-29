# SecretGuard final çalışma planı

Başlangıç: 29 Kasım 2026. Mevcut motor v0.4.0; 47 arayüz dışı test yeniden geçti.
Amaç: projeyi ve final demo/sunumunu 1 Aralık'a hazır etmek; 8–10 sayfalık final
raporunu ders dosyasındaki 5 Aralık tesliminden önce bitirmek.

## Kesin kural

Hoca mevcut yöntemi olumlu buldu ve değişikliklerin yeni ayrılmış veride ölçülmesini
istedi. Testi görüp kuralları değiştirerek aynı testi bağımsız başarı diye sunmayacağız.
Birden fazla geliştirme değişikliğini geliştirme verisinde tamamlayıp tek final sürümü
donduracağız. Yeni testin sonucu ne olursa olsun kaydedeceğiz.

## Aşamalar ve tamamlanma ölçütleri

| Sıra | İş | Yaklaşık süre | Tamamlanmış sayılması için |
|---|---|---|---|
| 1 | Bağlam, kapsam, test/hash ve dosya denetimi | 45–60 dk | Güncel sürüm/sonuçlar doğrulandı; ilgisiz klasörler ayrıldı; ilerleme kaydı açıldı |
| 2 | Final testini ayırma ve son motor iyileştirmeleri | 2–4 saat | Tüm görülmüş 40 repo dışlandı; yeni split sonucu görmeden seçildi; geliştirme hatalarına genel düzeltmeler ve anlamlı regresyonlar eklendi |
| 3 | Final sürümü sabitleme ve bağımsız karşılaştırma | 45–90 dk | Kod/ayar/araç/veri hash'leri sabit; aynı yeni dosyalarda eski/final sürüm ve iki araç; sonuçlar değişmeden saklı |
| 4 | Arayüz, demo ve teslim edilebilir sürüm | 60–90 dk | Üç mod, hata/boş sonuç/atlanan dosya, maskeli JSON/CSV ve karşılaştırma ekranları doğrulandı |
| 5 | Final sunumu ve konuşma notları | 2–3 saat | Düzenlenebilir PPTX, PDF yedeği, doğru sayılar, okunaklı grafikler ve prova akışı |
| 6 | 8–10 sayfalık final raporu | 3–4 saat | PDF/düzenlenebilir kaynak; amaç, yöntem, veri, sonuç, sınır, dersler ve kaynakça; sayfa ve görsel kontrol |
| 7 | Prova, kaynak kod kaydı ve son paket kontrolü | 60 dk | Kurulum tekrarlanabilir; seçili dosyalar sürümlenmiş; final demo yedeği ve teslim paketi hazır |

Süreler iş tahminidir, garanti veya hoca gereksinimi değildir. Uygulama ve demo
hazırlığı ilk sunum tarihine kadar önceliklidir; rapor taslağı aynı sonuç tablosundan
üretilir, son düzenleme 5 Aralık'tan önce biter. Motor geliştirme döngüsü süreyle
sınırlı tutulur; yalnız skoru yükseltmek için yeni testler aranmamalıdır.

## Motor geliştirmesinde odak

- Mevcut geliştirme örneklerinde FP/FN'yi gerçek sözdizimi/bağlam nedenlerine ayır.
- En çok kayba yol açan genel biçimleri ve yanlış alarm nedenlerini düzelt.
- Regex/entropi/filtre kapsamını koru; yeni ücretli model, geçmiş Git taraması veya
  büyük mimari/arayüz değişimi ekleme.
- Düzeltmeler aynı satırın kopyasına ezberlenmiş regex'ler olmamalı. Test çiftlerinde
  hem gerçek sabit hem dış kaynak/yer tutucu/zararsız benzeri bulunmalı.
- Zayıf parolaları/test klasörlerini topluca eleme; filtrelerin kaybettirdiği TP'yi ölç.
- Mevcut test skorunu yeni sürüm skoru gibi kullanma. Motor değişmezse v0.4'ün
  dondurulmuş testini açık sürüm bilgisiyle kullanmak geçerlidir; gereksiz yeni motor
  değişikliği veya benchmark yapılması hedef değildir.

## Yeni test ayrıntısı

1. Üç eski manifestten tüm gözlenmiş repo ID ve dosya hash'lerini birleştir.
2. Henüz görülmemişlerden sonuç bağımsız deterministik seçim yap; örneğin SHA-256
   sırasındaki sonraki 10 repo. Seçim büyüklüğünü skoru görmeden kaydet.
3. Eksik dosya, meta/data uyuşması ve tam dosya kopyalarını kontrol et. Eksik dosya
   çıkarsa sonucu iyi olacak repo seçmek yerine kapsam politikasını önceden yaz.
4. Yeni test kodunu/etiketlerini tuning için açma. Eski test kullanılacaksa geliştirme
   olarak açıkça yeniden sınıflandır ve yeni testten ayrı tut.
5. Son motor, ölçüm ve araç hash'lerini taramadan önce dondur. Yeni ve eski motoru
   aynı dosyalarda çalıştır; üç modu ve iki harici aracı ortak birimle karşılaştır.
6. Satır/PEM blok/PEM dışı ayrımını, X/çelişki/etiketsiz/atlama sayılarını koru.
7. Test açıldıktan sonra skor iyileştirmek için değişiklik yapma. Zorunlu doğruluk
   düzeltmesi varsa eski sonucu koru ve yeni ölçüm gereğini açıkça kaydet.

## Sunum iskeleti — yaklaşık 8–10 slayt

1. Problem, hedef kullanıcı ve proje amacı.
2. Uygulama akışı: dosyalar → tespit → filtre → maskeli bulgu.
3. Üç yöntemin farkı; entropinin neyi ölçtüğü.
4. Hocanın feedbacki ve yaptığımız üç ek çalışma.
5. CredData seçimi, sürüm sabitleme, ortak ölçüm birimi ve veri ayrımı.
6. Nihai ölçüm tablosu/grafiği; aynı girdilerde sürüm ve araç karşılaştırması.
7. İki maskeli hata örneği ve filtre/recall dengesi.
8. 15 AI örneğindeki gömülü sabit/yer tutucu/dış kaynak kullanımı; yeniden ölçüm sınırı.
9. Kısa canlı demo veya ona ayrılmış geçiş slaytı.
10. Sonuç, sınırlılıklar ve öğrenilenler; kısa kaynak listesi.

İngilizce slayt/Türkçe konuşma notu geçmiş hazırlık tercihidir; zorunlu ders kuralı
değil. Konuşma hedefi 6–8 dk + yaklaşık 2 dk demo; kesin süre öğrenilirse uyarlanır.
Sade, teknik, okunaklı tasarım; büyük yazı, tutarlı renk ve gerçek ekran/ölçüm.
Canlı API çağrısı, paket kurulumu ve büyük dataset taraması sahnede yapılmaz.

## Rapor iskeleti — toplam 8–10 sayfa

- Problem, amaç ve kapsam.
- Tasarım/mimari, üç yöntem ve maskeleme.
- Veri seçimi, değerlendirme protokolü, araç ayarları.
- Sonuçlar, sürüm değişiklikleri ve hata analizi.
- AI kodu deneyi ve etiket duyarlılığı.
- Sınırlılıklar, sonuç ve öğrenilenler.
- Kaynaklar. Kapak/kaynakça dahil toplam sayfa sayısını kontrol et.

Sunum, rapor ve arayüz aynı dondurulmuş sonuçtan beslenmeli. Geçmiş düşük sonuçlar
bağlamıyla korunmalı; farklı bölümler arasında yanıltıcı “önce/sonra” grafiği yok.

## Son demo kontrolü

- Sahte değer içeren demo klasörü ve sabit beklenen bulgular.
- Üç yöntemin farkını gösterecek küçük örnekler; maskeli değer ve doğru konum.
- Geçersiz klasör, boş sonuç, dosya filtresi ve atlama nedeni.
- Gerçek indirilen JSON/CSV dosyalarını açma; ham değer olmadığını kontrol etme.
- Final karşılaştırma ve AI ekranında sürüm/veri bölümü doğru.
- İnternet kesilirse uygulama çalışıyor; PDF/ekran/video yedeği mevcut.

## Git ve teslim paketi

Root henüz Git değil. Yerel kaydı exact allowlist ile yap; ilgisiz arXivisual/NVIDIA,
veri seti, tool binary, sanal ortam ve anahtarları dışla. `results/` tümü ignore
edildiğinden seçili maskeli özetleri açık bir teslim klasörüne kopyalamayı veya
incelemeden sonra kontrollü istisna eklemeyi planla. Uzak depo adı/verilen izin
olmadan push hedefi uydurma. Git geçmişini geriye tarihleyerek varmış gibi üretme.

Beklenen final dosyaları: kaynak+testler, README/kurulum, son manifest/freeze ve
maskeli ölçüm özeti, `SecretGuard_Final_Sunumu.pptx`, PDF yedeği,
`SecretGuard_Final_Rapor.pdf`, düzenlenebilir rapor ve konuşma/prova notları.
