# Çalışma planı

## Tamamlanan ilk adım
- [x] Proje önerisi ve hoca geri bildirimi incelendi.
- [x] CredData'nın resmi açıklaması ve etiket kuralları incelendi.
- [x] Deney protokolü yazıldı; belirsiz/etiketsiz örnekler ayrıldı.
- [x] Üç modlu ilk tarama motoru, maskeli JSON CLI ve yerel geliştirme örneği yazıldı.

## Sıradaki adımlar
- [x] CredData Ubuntu/WSL içinde hazırlandı; yerel revizyon ve seçilen dosya hash'leri kaydedildi.
- [x] Metadata okuyucu, deterministik alt küme manifesti ve ölçüm kodu eklendi.
- [x] İlk 10 repo/261 dosyada üç modlu geliştirme başlangıç ölçümü yapıldı; değerlendirme bölümü taranmadı.
- [ ] Tüm veri setinde eksik 6 dosyanın Linux kopyasıyla karşılaştırmasını yap; bu eksikler seçilen alt kümede değil.
- [ ] `262e8107` reposunda toplanmış lisans dosyası bulunmadı; yeniden dağıtımdan önce lisans kaynağını doğrula.
- [x] .env/YAML, PEM özel anahtarları, URL parolaları ve kaçışlı dizeler için ilk destek eklendi.
- [x] Entropi için bağlam filtresi eklendi; ilk sürümün sonuçları ve kaynak kodu korundu.
- [x] Gitleaks/detect-secrets çıktıları için ortak konum dönüştürücü ve karşılaştırma çalıştırıcısı eklendi.
- [x] Gitleaks 8.30.1 ve detect-secrets 1.5.0 kuruldu; 261 geliştirme dosyasında karşılaştırma tamamlandı.
- [x] PEM blok bazlı ek ölçüm ve PEM dışı satır tablosu eklendi; tam credential/span ölçümü yapılmış sayılmaz.
- [x] Streamlit arayüz kodu: klasör/yöntem seçimi, dosya/satır açıklaması, maskeli JSON/CSV ve kayıtlı karşılaştırma görünümleri eklendi.
- [x] Streamlit kullanıcı terminalinde kuruldu; ilk tarama ve geliştirme karşılaştırması ekranları kullanıcı görüntüleriyle doğrulandı.
- [ ] Otomatik AppTest ve indirme akışının tamamını doğrula; önceki AppTest çalışması bu ortamda sonuçlanmadı.
- [ ] 19 Kasım: çalışan demo, ilk bağımsız sonuçlar, sınırlılıklar ve kalan işler.
- [x] AI kodu deneyi, tarama öncesi asistan etiketlemesi ve üç araçla ölçüm tamamlandı.
- [x] AI deneyi için 5 istem x 3 tekrar, Groq veri toplama betiği ve kör etiketleme protokolü hazırlandı.
- [x] Groq openai/gpt-oss-20b ile 15 yanıt toplandı; dosya/yanıt hash'leri doğrulandı.
- [x] Asistan statik incelemesiyle tarama öncesi etiketler hazırlandı ve hash ile donduruldu; bağımsız insan incelemesi değildir.
- [x] Dondurulan AI etiketlerine karşı üç araç çalıştırıldı; sonuçlar docs/ai_results.md ve results/ai_comparison.json içinde.
- [ ] Final için test bölümünü dondurup sonuçları üret; 8-10 sayfalık raporu yaz.

İlk CredData geliştirme sonucu `results/development_baseline.json` içinde; açıklaması `docs/history/development_baseline.md`.
v0.2 ölçümü `results/development_v0_2.json` içinde. Kullanıcı PowerShell oturumunda kurulum ve karşılaştırma tamamlandı.
Güncel karşılaştırma `results/tool_comparison.json`, açıklaması `docs/history/tool_comparison.md` içinde.
Eski `results/tool_comparison_pending.json` kurulum öncesi durumu gösterir.
Tek komutlu kurulum/karşılaştırma: `python scripts/run_comparison.py`.
Sentetik demo ve geliştirme ölçümü final değerlendirmesi değildir.

## Bağımsız değerlendirme tamamlandı
- [x] FP/FN kural/kategori/repo analizi ve veri bileşimi karşılaştırması yapıldı: docs/history/error_analysis.md.
- [x] AI etiket duyarlılığı analiz edildi; orijinal dondurulmuş etiketler korundu.
- [x] Motor ve araçlar sabitlendi; ayrılmış 248 dosyada karşılaştırma yapıldı.
- [x] PEM dışı ek ölçüm yapıldı; bu bölümde PEM etiketli blok yok.
- [x] Bağımsız ve AI sonuçları arayüze eklendi; altı CredData görünümü ve AI raporu veri/hash düzeyinde doğrulandı.
- [x] Ara değerlendirme için 7 slaytlık içerik, konuşma notları ve demo akışı docs/history/mid_milestone_script.md içinde hazırlandı; PPTX dosyası oluşturulmadı.
- [ ] Güncel ekranları tarayıcıda ve indirmeleri uçtan uca doğrula; sunum provasını yap.
- Sonuçlar: docs/history/heldout_results.md. SecretGuard 1 dosyayı boyut sınırı nedeniyle atladı; 247 dosya okudu.

- [x] Ek insan onayı iş akışı kaldırıldı; etiketleme yöntemi ve duyarlılık analizi raporda korundu.
- [x] Hata yoğunlaşması, veri bileşimi ve AI etiket duyarlılığı ara değerlendirme sunum içeriğine eklendi.

## 17 Kasım: v0.3 kalite geliştirmesi

- [x] v0.2 canlı demo ve dört indirme gerçek tarayıcıda doğrulandı; results/ui_checks/live_check.json.
- [x] Geliştirme hatalarına göre atama/komut biçimleri ve bağlam filtreleri iyileştirildi.
- [x] Doğrudan parola karşılaştırması yapan Python sözlükleri için statik destek eklendi.
- [x] Geliştirmede filtreli TP 231→255, FP 60→38; 40 arayüz dışı test geçti.
- [x] Sonraki 10 repo önceden ayrıldı; v0.3 sabitlendi; 736 dosyada iki sürüm ve iki harici araç karşılaştırıldı.
- [x] Yeni veride PEM dışı F1 %7,88→%8,37: genel tespit sorunu çözülmedi; sonuçlara göre tekrar ayar yapılmadı.
- [x] Bilinen AI örneklerinde yeniden ölçüm 1/5→5/5; bağımsız başarı diye sunulmaz.
- [x] Arayüze v0.3/yeni değerlendirme ayrımı eklendi; eski sonuçlar korundu.
- [ ] Güncellenmiş sonuçlarla sunum dosyasını ve final raporunu oluştur.

Güncel teknik değerlendirme: docs/history/refinement_v0_3.md. Önceki kontrol listeleri tarihsel ilerlemeyi içerir.

## 17 Kasım: v0.4 biçim desteği

- [x] Önceki v0.3 bölümündeki en büyük kaçırma kaynağı tırnaksız kriptografik test girdileri olarak belirlendi.
- [x] Bu bölüm açıkça geliştirme verisine katıldı; sonraki 10 repo yeni test olarak ayrıldı.
- [x] Metin yapılandırması, kriptografik Key, Basic/Bearer, JWT ve anahtar çağrısı desteği eklendi.
- [x] PEM isimleri ve düşük entropili hex adayları için filtre eklendi; 47 test geçti.
- [x] Yeni 172 dosyada filtreli F1 %44,70→%50,90; TP +12, FP +3. Sonuç sonrası ayar yapılmadı.
- [x] AI yeniden ölçümü 5/5 sabit aday satırını korudu; bağımsız test diye sunulmaz.
- [x] Arayüze v0.4 ve önceki deneyler için açık sürüm seçimi eklendi.

Güncel teknik değerlendirme artık docs/history/refinement_v0_4.md içindedir.
