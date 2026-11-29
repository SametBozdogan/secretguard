# SecretGuard — final sunum konuşma ve demo notları

Slaytlar İngilizce, konuşma Türkçe. Her slaydın ayrıntılı Türkçe notu PPTX'in
"Konuşmacı notları" bölümündedir (`SecretGuard_Final_Sunumu.pptx`). Bu dosya akış,
süre, demo adımları ve olası sorular içindir. Hedef: ~7 dk anlatım + ~2 dk demo.

## Süre planı

| Slayt | Konu | Süre |
|---|---|---|
| 1–2 | Giriş, problem, kapsam | 0:50 |
| 3–4 | Motor ve üç mod; 8 / 9 / 3 örneği | 1:20 |
| 5–6 | Hoca geri bildirimi; veri bölümleri ve ölçüm kuralı | 1:30 |
| 7–8 | Final sonuç; v0.4 → v0.5 aynı girdide | 1:40 |
| 9–10 | Hata örnekleri; AI deneyi | 1:30 |
| 11 | Canlı demo | 2:00 |
| 12 | Sonuç, sınırlılıklar, dersler | 0:40 |

## Sunumdan önce (5 dk)

```powershell
cd C:\Users\Samet\bil420-project
python scripts/run_app.py
```

- Tarayıcıda `http://127.0.0.1:8501` açık olsun; terminal kapanmasın.
- Klasör yolu kutusuna yapıştırmak için hazır tut:
  `C:\Users\Samet\bil420-project\examples\demo_methods`
- Yedek: `SecretGuard_Final_Sunumu.pdf` ve `results/ui_checks/final_*.jpg`.
- İnternet gerekmez. Sahnede paket kurulumu, büyük veri taraması, API çağrısı yok.

## Demo akışı (~2 dk)

1. **Klasör tara** → yol: `examples\demo_methods`, yöntem **Regex** → *Taramayı başlat* → **8 bulgu**.
   "Çeviri dosyasındaki 'Password' etiketi ve adını taşıyan sabit de işaretlendi."
2. Yöntem **Regex + entropi** → **9 bulgu**. "Bağlamsız rastgele bir kimlik eklendi."
3. Yöntem **Regex + entropi + filtre** → **3 bulgu**: `client.js:2`, `config.yml:3`, `vectors.txt:3`.
   Tabloda *Değer* sütunu `[REDACTED]`, *Açıklama* sütunu kuralın nedenini veriyor.
4. **Tüm bulguları CSV indir** → dosyayı aç: değer yok, yalnız `[REDACTED]`.
5. Yol: `examples\demo_empty` → 0 bulgu, 1 atlanan (`logo.bin`, binary) ve
   "sır olmadığını garanti etmez" uyarısı. İsteğe bağlı: var olmayan yol → hata mesajı.
6. **Araç karşılaştırması** → "Final değerlendirme (v0.5)", "PEM dışı satırlar": tabloyu göster.
7. Zaman kalırsa **AI kodu deneyi** → v0.5 notu: "bilinen örneklerde yeniden ölçüm".

Beklenen değerler `tests/test_demo_methods.py` ile sabittir; demo öncesi
`.\.venv\Scripts\python.exe -m unittest tests.test_demo_methods` ile kontrol edilebilir.

## Olası sorular ve kısa cevaplar

- **Neden Gitleaks'ten düşük precision?** Gitleaks bilinen biçimlere odaklı; genel parola
  atamalarını çoğunlukla bırakıyor. Biz recall'u önceledik; yanlış alarmların çoğu test
  verisi ve UI metni. Final PEM dışı: biz P %58,5 / R %88,5; Gitleaks P %97,9 / R %13,9.
- **v0.5 gerçekten daha mı iyi?** Aynı 657 dosyada evet ama az: +14 TP, −5 FP, F1 +0,85 puan.
  Geliştirme verisindeki büyük kazanç yeni veride küçüldü; bunu açıkça raporluyoruz.
- **Testi gördükten sonra değiştirdin mi?** Hayır. Bölüm motor değişikliğinden önce
  ayrıldı, kod/araç hash'leri `experiments/final_freeze.json`'da, tek çalıştırma.
- **Neden test klasörlerini dışlamıyorsun?** Gerçek sızıntılar test ve örnek dosyalarda da
  olur; toplu dışlama skoru artırır ama gerçek riski gizler.
- **AI'da 5/5 bağımsız mı?** Hayır; o örnekleri gördükten sonra motoru geliştirdim. Etiketler
  de bağımsız insan değil, tarama öncesi asistan statik incelemesi.
- **Anahtarlar gerçek mi?** Doğrulama yapılmıyor; bulgu "incelenmesi gereken aday" demektir.
