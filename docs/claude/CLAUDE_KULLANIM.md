# Claude Code'a geçiş — Samet için kullanım

## Önerilen yol: aynı bilgisayardaki proje klasörünü aç

Claude Code'u **C:\Users\Samet\bil420-project** klasöründe başlat.
Yerel Code oturumunda proje dosyalarını tek tek yüklemene gerek yoktur. Kök dizindeki
`CLAUDE.md` kalıcı proje talimatlarını, devir belgesi ayrıntıları içerir.

PowerShell:

```powershell
cd C:\Users\Samet\bil420-project
claude
```

29 Kasım'daki bu oturumun PATH kontrolünde `claude` bulunamadı. Bu, VS Code veya
masaüstü Code arayüzünün kurulu olmadığı anlamına gelmez. Code arayüzünü zaten
kullanıyorsan projeyi orada açabilirsin. CLI yoksa resmî Windows kurulum seçeneklerinden
biri aşağıdaki komuttur; bu devir hazırlanırken bilgisayara kurulum yapılmadı:

```powershell
winget install --id Anthropic.ClaudeCode -e
```

Kurulumdan sonra yeni PowerShell açıp `claude --version` ile kontrol et. Oturum
açılışını kendi hesabınla tamamla. Hesap anahtarını sohbete veya proje dosyasına yazma.

VS Code tercih ediyorsan resmî **Claude Code** eklentisi isteğe bağlıdır. Proje
klasörünü açıp eklentinin Code sohbetine aşağıdaki prompt dosyasının metnini yapıştır.

## İlk mesaj

`docs/claude/CLAUDE_START_PROMPT.txt` dosyasının tamamını yapıştır. Sonra Claude'un:

- projenin **SecretGuard** olduğunu,
- hocanın son feedbackini,
- v0.4 ve görülmüş 40 repo bilgisini,
- yeni motor değişikliği için yeni test gereğini,
- final PPTX/PDF ve 8–10 sayfa rapor hedefini

doğru anladığını ilk yanıtında kontrol et. Yalnızca özet/plan verip durmaması promptta
belirtilmiştir. İlerlemesini `docs/FINAL_PROGRESS.md` dosyasında tutmasını istedik.

## Eklenti / MCP gerekli mi?

| Bağlantı / araç | Durum | Bu proje için kullanım |
|---|---|---|
| Claude Code yerel proje erişimi | Gerekli | Dosyaları okumak/düzenlemek ve terminal komutlarını çalıştırmak |
| Python 3.11 + mevcut `.venv` | Zaten mevcut | Motor, testler, ölçüm, uygulama |
| Git for Windows | Zaten mevcut | Yerel sürüm kaydı; kökte repo henüz oluşturulmadı |
| Resmî VS Code Claude Code eklentisi | İsteğe bağlı | Terminal yerine editör içinden çalışma |
| Tarayıcı otomasyonu / Playwright MCP | Başlangıç için şart değil | Final UI için varsa kullanılabilir; olmayan kontrol yapılmış sayılmaz. Claude uygun yerel tarayıcı testi kurabilir |
| GitHub MCP | Şart değil | Yerel Git için gerekmez. Uzak depo adresiyle push ayrıca belirlenir |
| Canva MCP | Şart değil | PPTX yerel araçlarla hazırlanabilir; Canva hesabı bağlamak gerekmiyor |
| Groq / yeni API anahtarı | Gerekmiyor | Mevcut 15 AI çıktı ve kayıtlar yeterli; gereksiz yeniden toplama yok |
| Genel filesystem MCP | Gerekmiyor | Claude Code zaten açılan yerel klasörde çalışır |

Bu devir kapsamında hesap bağlantısı, eklenti kurulumu veya izin kapatma yapılmadı.
Varsayılan izinleri kapatan bayraklarla başlatma zorunluluğu yoktur.

## Hangi dosyaları vermelisin?

**Aynı bilgisayarda Claude Code:** doğru klasörü açman ve promptu vermen yeterli.
Gerekli dosyalar bu klasörde zaten var. İlk okunacaklar:

1. `CLAUDE.md`
2. `docs/claude/CLAUDE_HANDOFF.md`
3. `docs/claude/FINAL_WORK_PLAN.md`
4. `docs/reports/SecretGuard_Project_Proposal_Samet_Bozdogan.pdf`
5. `Intro_to_Cyber_Security.pdf` (final şartları: s.3/4/9)
6. `docs/history/refinement_v0_4.md` ve sonuç/manifest kaynakları.

**Başka bilgisayara/yalnız sohbet ekranına aktarım:**
`docs/handoff/SecretGuard_Claude_Devir_Paketi.zip` içindeki seçili kod, testler,
talimatlar, raporlar ve maskeli deney kayıtlarını kullan. Sohbet Code oturumu değildir;
dosyayı yüklemek yerel bilgisayarında uygulamayı çalıştırma yeteneği sağlamaz.

Arşiv tam veri seti/yürütme ortamı yedeği değildir. CredData dosyaları, `.venv`,
araç binary'leri, ham API yanıtları ve ilgisiz projeler yoktur. Başka bilgisayarda
tam benchmark için veri ve ortam resmî/proje adımlarıyla ayrıca hazırlanmalıdır.
AI yeniden üretiminde ham yanıt hash kontrolü için orijinal yerel AI klasörü gerekir;
paketteki maskeli sonuçların incelenmesi için yeni Groq isteği gerekmez.

## Kontrol listesi

- Claude'u `arXivisual-main` içinde değil doğru kökte aç.
- İlk promptu tam gönder; eski sohbeti kopyalaman gerekmiyor.
- Yeni değerlendirme dosyalarının tuning sırasında açılmaması kuralını koru.
- Motor değişirse eski 172 dosyayı “yeni bağımsız test” saymasına izin verme.
- Finalde hangi dosyaların üretildiğini, testlerin ne zaman çalıştığını ve kanıt
  yollarını iste. Gerçekleşmeyen başarı/indirme/kurulum tamamlandı sayılmamalı.

Resmî kaynaklar (29 Kasım 2026 kontrolü):
- https://code.claude.com/docs/en/quickstart
- https://code.claude.com/docs/en/memory
- https://code.claude.com/docs/en/vs-code
- https://code.claude.com/docs/en/mcp
