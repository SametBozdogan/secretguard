# SecretGuard — final sunum konuşma ve demo notları (5 dk: 4 dk sunum + 1 dk soru)

Slaytlar İngilizce, konuşma Türkçe. Desteden yalnız **ilk 6 slayt** anlatılır; demo 3. slaytta.
7. slayttan sonrası "Backup": yalnız soru gelirse açılır. Her slaydın tam konuşma metni
PPTX'in konuşmacı notlarında, süresiyle birlikte yazılı.

## Süre planı (toplam 4:00)

| Slayt | Ne anlatılır | Süre | Bitiş |
|---|---|---:|---:|
| 1 | Problem: koda yazılan sır, depo kopyalandıkça yayılır | 0:20 | 0:20 |
| 2 | Akış ve üç mod (regex / entropi / filtre) | 0:30 | 0:50 |
| 3 | **Canlı demo** | 1:20 | 2:10 |
| 4 | Ölçüm yöntemi: CredData, aynı dosyalarda 2 araç, dondur + yeni veri | 0:30 | 2:40 |
| 5 | Final sonuç ve v0.4 → v0.5 | 0:50 | 3:30 |
| 6 | LLM kodu sonucu + özet + ders | 0:25 | 3:55 |

Süre aşılırsa: 4. slaytta yalnız "gerçek veri, iki araç, kurallar ölçümden önce donduruldu"
cümlesini söyle ve geç. 5. slaytta yalnız iki sayı: "recall %88, precision %59; Gitleaks tam tersi".

## Sunumdan önce (5 dk, sırayla)

```powershell
cd C:\Users\Samet\bil420-project
python scripts/run_app.py
```

1. Tarayıcıda `http://127.0.0.1:8501` açılsın; terminal açık kalsın.
2. Klasör yolu kutusuna önceden yaz: `C:\Users\Samet\bil420-project\examples\demo_methods`.
   Yöntem: **Regex + entropi + filtre**. Henüz *Taramayı başlat*'a basma.
3. Tarayıcıyı ve PowerPoint'i Alt+Tab ile hızlı geçilecek şekilde aç.
4. Yedek: `SecretGuard_Final_Sunumu.pdf` ve `results/ui_checks/final_scan_demo_methods.jpg`.
   Uygulama açılmazsa bu ekran görüntüsünü göster ve aynı cümleleri söyle.

İnternet gerekmez. Sahnede paket kurulumu, büyük veri taraması veya API çağrısı yok.

## Demo (1:20) — üç adım

1. *Taramayı başlat* → **3 bulgu** (`client.js:2`, `config.yml:3`, `vectors.txt:3`).
   "Her bulguda dosya, satır, yöntem ve neden var; değer sütunu her zaman REDACTED."
2. Yöntemi **Regex** yap → *Taramayı başlat* → **8 bulgu**.
   "Çeviri dosyasındaki 'Password' etiketi gibi zararsız satırlar da geldi; filtrelerin işi bu."
3. *Tüm bulguları CSV indir* → dosyayı aç → yalnız `[REDACTED]`.
   "Araç bulduğu sırrı başka bir yere sızdırmıyor."

Zaman kalmazsa 3. adımı atla, yalnız "dışa aktarımlar da maskeli" de.
Beklenen sayılar `tests/test_demo_methods.py` ile sabit:
`.\.venv\Scripts\python.exe -m unittest tests.test_demo_methods`

## 1 dakikalık soru-cevap için kısa cevaplar

Cevaplar 15–20 saniye olmalı; ayrıntı gerekirse ilgili yedek slaydı aç.

- **Neden Gitleaks'ten düşük precision?** Gitleaks bilinen biçimlere odaklanıyor, genel
  parolaları bırakıyor. Biz kaçırmamayı önceledik; yanlış alarmların çoğu test verisi.
  (Yedek: "Where it still fails".)
- **v0.5 gerçekten daha mı iyi?** Aynı 657 dosyada evet ama az: +14 TP, −5 FP.
  (Yedek: "Final changes, measured on identical inputs".)
- **Testi gördükten sonra değiştirdin mi?** Hayır; bölüm önceden ayrıldı, kod hash ile
  donduruldu, test bir kez çalıştı.
- **Neden test klasörlerini dışlamıyorsun?** Gerçek sızıntılar oralarda da olur; skor artar
  ama risk gizlenir.
- **AI sonucu bağımsız mı?** Hayır; örnekleri önceden gördüm, etiketler bağımsız insan değil.
  (Yedek: "LLM code: 4 of 15 files embed a credential".)
- **Anahtarlar gerçek mi?** Doğrulama yapmıyoruz; bulgu "incelenmesi gereken aday" demek.
