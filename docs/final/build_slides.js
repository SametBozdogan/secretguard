// Builds docs/final/SecretGuard_Final_Sunumu.pptx from the frozen result files.
// Run from the project root:  set NODE_PATH=.work-docs\node_modules && node docs/final/build_slides.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.APPLY_THEME || path.join(__dirname, "..", "..", ".work-docs", "apply_theme.js"));

const root = path.resolve(__dirname, "..", "..");
const R = JSON.parse(fs.readFileSync(path.join(root, "results/final_comparison.json"), "utf8"));
const AI = JSON.parse(fs.readFileSync(path.join(root, "results/ai_comparison_v0_5_0.json"), "utf8"));
const nonPem = (name) => R.supplementary_views[name].non_pem_lines;
const pct = (v) => Math.round(v * 1000) / 10;
const tr = (x) => String(x).replace(".", ",");
const f = nonPem("0.5.0 filtered"), g = nonPem("gitleaks");

const THEME = {
  name: "SecretGuard",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2933", lt1: "FFFFFF", dk2: "16323A", lt2: "EEF2F1",
    accent1: "E4A11B", accent2: "2F7F6F", accent3: "C2453D",
    accent4: "6B7A8F", accent5: "8DB596", accent6: "3D5A80",
    hlink: "2F7F6F", folHlink: "6B7A8F",
  },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "SecretGuard - Final Sunumu";
pres.lang = "tr-TR";
pres.author = "Samet Bozdogan";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.5, w: 8.8, h: 1.2, fontSize: 40, bold: true, color: C.background1, valign: "bottom" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.85, w: 8.8, h: 1.6, fontSize: 18, color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  margin: [0.5, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75, fontSize: 28, bold: true, color: C.text2, valign: "middle", align: "left" }, text: "" } },
    { text: { text: "SecretGuard · BİL420 · Samet Bozdoğan", options: { x: 0.5, y: 5.25, w: 6, h: 0.25, fontSize: 9, color: C.accent4 } } },
  ],
  slideNumber: { x: 9.0, y: 5.25, w: 0.5, h: 0.25, fontSize: 9, color: C.accent4, align: "right" },
});

let n = 0;
function textBox(slide, text, opts) {
  n += 1;
  slide.addText(text, { isTextBox: true, objectName: `t${n}`, margin: 0.05, fontSize: 14, color: C.text1, valign: "top", ...opts });
}
function card(slide, x, y, w, h, fill) {
  n += 1;
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: `c${n}`, x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 }, line: { color: fill || C.background2 } });
}
function pill(slide, x, y, text, fill) { // motif: amber "redacted" tag
  card(slide, x, y, Math.max(0.9, 0.11 * text.length + 0.3), 0.32, fill || C.accent1);
  textBox(slide, text, { x, y, w: Math.max(0.9, 0.11 * text.length + 0.3), h: 0.32, fontSize: 11, bold: true, color: C.text1, align: "center", valign: "middle", fontFace: "Courier New" });
}

let SECTION = "Sunum";
function slide1() {
let s = pres.addSlide({ masterName: "DARK", sectionTitle: SECTION });
s.addText("SecretGuard", { placeholder: "title" });
s.addText("Koda yazılmış parola, API anahtarı ve token'ları kod paylaşılmadan önce bulur\nSamet Bozdoğan · 211101009\nBİL420/520 Siber Güvenliğe Giriş · Dr. Çağrı Burak Aslan", { placeholder: "body" });
pill(s, 0.6, 4.6, 'parola = "[REDACTED]"');
s.addNotes("(~20 sn) Merhaba, ben Samet Bozdoğan. Bir parola ya da API anahtarı koda yazıldığında, depo her kopyalandığında onunla birlikte yayılır. SecretGuard bunu kod paylaşılmadan önce, internete bir şey göndermeden yakalayan yerel bir araç.");

}
function slide2() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("Koddaki sır, her kopyayla birlikte yayılır", { placeholder: "title" });
const probs = [
  ["Kim", "Yapılandırma, betik ve testleri incelemeden commit'leyen öğrenciler ve küçük ekipler"],
  ["Risk", "Tek bir parola veya anahtar veritabanına, bulut hesabına ya da CI'ya erişim verebilir"],
  ["Amaç", "Dosya / satır / yöntemi gösteren, değeri asla yazdırmayan yerel, çevrimdışı tarayıcı"],
];
probs.forEach(([h, b], i) => {
  const y = 1.3 + i * 1.2;
  card(s, 0.5, y, 5.6, 1.0);
  textBox(s, h, { x: 0.7, y: y + 0.12, w: 1.2, h: 0.4, fontSize: 18, bold: true, color: C.accent2 });
  textBox(s, b, { x: 1.9, y: y + 0.12, w: 4.1, h: 0.8, fontSize: 14 });
});
card(s, 6.5, 1.3, 3.0, 3.4, C.text2);
textBox(s, "Kapsam", { x: 6.75, y: 1.45, w: 2.6, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
textBox(s, [
  { text: "Python 3.11 CLI + Streamlit arayüzü", options: { bullet: true, breakLine: true } },
  { text: "Diskteki dosyalar; Git geçmişi değil", options: { bullet: true, breakLine: true } },
  { text: "Çevrimiçi anahtar doğrulama yok", options: { bullet: true, breakLine: true } },
  { text: "Maskeli JSON / CSV dışa aktarım", options: { bullet: true } },
], { x: 6.75, y: 1.95, w: 2.6, h: 2.6, fontSize: 14, color: C.background1, paraSpaceAfter: 8 });
s.addNotes("Problem şu: koda yazılmış bir parola, depo her kopyalandığında onunla birlikte yayılır. Hedef kullanıcı, kodunu yayımlamadan önce kontrol etmek isteyen öğrenciler ve küçük ekipler. Amaç: internete bir şey göndermeden çalışan, bulgunun dosya, satır ve yöntemini gösteren, ama değerin kendisini asla göstermeyen bir tarayıcı. Kapsam dışı olanlar: Git geçmişi taraması ve anahtarın gerçekten çalışıp çalışmadığını doğrulamak.");

}
function slide3() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("Tek motor, üç tespit yöntemi", { placeholder: "title" });
const steps = [
  ["Oku", "UTF-8 metin dosyası\n≤ 1 MB; binary ve\nbüyük dosya raporlanır"],
  ["Tespit", "Atama, yapılandırma,\nURL, PEM, JWT, AWS,\nOpenSSL hex kuralları"],
  ["Entropi", "Rastgele görünen\n≥ 20 karakterlik dize,\nShannon ≥ 4,0"],
  ["Filtre", "Yer tutucu, OID,\nad, çeviri, etiket,\nhata tablosu"],
  ["Rapor", "Dosya, satır, sütun,\nyöntem, neden;\ndeğer [REDACTED]"],
];
steps.forEach(([h, b], i) => {
  const x = 0.5 + i * 1.86;
  card(s, x, 1.4, 1.6, 2.2, i === 4 ? C.text2 : C.background2);
  textBox(s, h, { x: x + 0.1, y: 1.55, w: 1.4, h: 0.4, fontSize: 17, bold: true, align: "center", color: i === 4 ? C.accent1 : C.accent2 });
  textBox(s, b, { x: x + 0.1, y: 2.05, w: 1.4, h: 1.4, fontSize: 12, align: "center", color: i === 4 ? C.background1 : C.text1 });
  if (i < 4) s.addShape(pres.shapes.RIGHT_ARROW, { objectName: `arrow${i}`, x: x + 1.63, y: 2.38, w: 0.2, h: 0.24, rotate: 0, fill: { color: C.accent4 }, line: { color: C.accent4 }, flipH: false });
});
const modes = [["regex", "yalnız kurallar"], ["regex + entropi", "+ entropi adayları"], ["filtreli", "+ bağlam filtreleri"]];
modes.forEach(([m, d], i) => {
  const x = 0.5 + i * 3.05;
  pill(s, x, 4.0, m, i === 2 ? C.accent1 : C.background2);
  textBox(s, d, { x, y: 4.4, w: 2.8, h: 0.35, fontSize: 13, color: C.accent4 });
});
s.addNotes("(~30 sn) Araç dosyaları okur, kurallarla sırla ilişkili atamaları ve bilinen biçimleri arar; isteğe bağlı olarak Shannon entropisiyle rastgele görünen dizeleri ekler; son olarak yer tutucu, çeviri metni gibi zararsız durumları filtreler. Üç mod bu adımların birleşimi. Bulgular dosya, satır ve nedenle gelir; değer hiçbir yerde gösterilmez. Şimdi bunu canlı göstereyim.");

}
function slide4() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("Aynı klasör, üç farklı cevap", { placeholder: "title" });
[["8", "regex", "atamaya benzeyen her satırı bulur; arayüz metni ve adlar dahil"],
 ["9", "regex + entropi", "sır bağlamı olmayan rastgele bir kimliği de ekler"],
 ["3", "filtreli", "yalnız yerleştirilen üç sahte sırrı bırakır"]].forEach(([num, m, d], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.35, 2.8, 2.9, i === 2 ? C.text2 : C.background2);
  textBox(s, num, { x, y: 1.45, w: 2.8, h: 1.2, fontSize: 64, bold: true, align: "center", color: i === 2 ? C.accent1 : C.accent2, fontFace: "Cambria" });
  textBox(s, m, { x: x + 0.15, y: 2.7, w: 2.5, h: 0.35, fontSize: 16, bold: true, align: "center", color: i === 2 ? C.background1 : C.text1 });
  textBox(s, d, { x: x + 0.15, y: 3.1, w: 2.5, h: 1.0, fontSize: 13, align: "center", color: i === 2 ? C.background2 : C.text1 });
});
textBox(s, "examples/demo_methods: 4 sahte dosya (config.yml, client.js, Localizable.strings, vectors.txt). Beklenen sayılar bir birim testiyle sabit.", { x: 0.5, y: 4.45, w: 9, h: 0.5, fontSize: 11, color: C.accent4 });
s.addNotes("Bunu küçük bir örnek klasörle görelim. Dört sahte dosya var. Regex sekiz satır işaretliyor: gerçek sahte parolaların yanında çeviri dosyasındaki 'Password' etiketi ve adını taşıyan bir sabit de var. Entropi modu bir de bağlamsız rastgele kimlik ekliyor. Filtreli mod yalnız yerleştirdiğim üç sahte sırrı bırakıyor. Bu sayılar bir birim testiyle sabit; demoda aynısını göstereceğim.");

}
function slide5() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("Hocanın geri bildirimi yöntemi belirledi", { placeholder: "title" });
const fb = [
  ["Gerçek veri", "Yalnız sentetik dosyalar yerine Samsung CredData etiketli verisi"],
  ["Aynı girdide karşılaştırma", "Gitleaks 8.30.1 ve detect-secrets 1.5.0 aynı dosya kopyalarında"],
  ["LLM ile üretilen kod", "Ücretsiz bir LLM'in 15 çıktısında gömülü kimlik bilgisi arandı"],
];
fb.forEach(([h, b], i) => {
  const y = 1.3 + i * 0.95;
  s.addShape(pres.shapes.OVAL, { objectName: `num${i}`, x: 0.5, y: y + 0.08, w: 0.55, h: 0.55, fill: { color: C.accent2 }, line: { color: C.accent2 } });
  textBox(s, String(i + 1), { x: 0.5, y: y + 0.08, w: 0.55, h: 0.55, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle" });
  textBox(s, h, { x: 1.25, y, w: 3.6, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
  textBox(s, b, { x: 1.25, y: y + 0.36, w: 3.8, h: 0.5, fontSize: 13 });
});
card(s, 5.4, 1.3, 4.1, 2.75, C.text2);
textBox(s, "Uyduğumuz kural", { x: 5.65, y: 1.45, w: 3.6, h: 0.4, fontSize: 16, bold: true, color: C.accent1 });
textBox(s, "“Kuralları ölçümden önce sabitle; sonraki her değişikliği yeni ayrılmış veride ölç.”", { x: 5.65, y: 1.9, w: 3.6, h: 1.2, fontSize: 15, italic: true, color: C.background1 });
textBox(s, "Ara rapor geri bildiriminin özeti", { x: 5.65, y: 3.45, w: 3.6, h: 0.4, fontSize: 11, color: C.background2 });
s.addNotes("Hocamın geri bildirimi projenin yöntemini belirledi. Bir: sentetik örnekler yerine Samsung CredData etiketli verisi. İki: aynı dosyalarda Gitleaks ve detect-secrets. Üç: ücretsiz bir LLM'in ürettiği kodlarda gömülü kimlik bilgisi incelemesi. Ara rapora gelen son yorum da şuydu: kuralları ölçümden önce sabitle ve her yeni değişikliği yeni ayrılmış veride ölç. Final sürümde bu kurala uydum.");

}
function slide6() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("İstendiği gibi ölçüldü: yeni veri, sabit kurallar", { placeholder: "title" });
const tl = [
  ["v0.2", "geliştirme 10 repo\ntest 10 repo (248 dosya)"],
  ["v0.3", "yeni test 10 repo\n(736 dosya)"],
  ["v0.4", "yeni test 10 repo\n(172 dosya)"],
  ["v0.5 final", `geliştirme: görülen 40 repo\ntest 10 yeni repo (${R.input_files} dosya)`],
];
s.addShape(pres.shapes.LINE, { objectName: "timeline", x: 0.8, y: 2.05, w: 8.4, h: 0, line: { color: C.accent4, width: 2 } });
tl.forEach(([v, d], i) => {
  const x = 0.6 + i * 2.3;
  s.addShape(pres.shapes.OVAL, { objectName: `dot${i}`, x: x + 0.75, y: 1.88, w: 0.34, h: 0.34, fill: { color: i === 3 ? C.accent1 : C.accent2 }, line: { color: C.background1, width: 2 } });
  textBox(s, v, { x, y: 1.35, w: 1.9, h: 0.4, fontSize: 16, bold: true, align: "center", color: C.text2 });
  card(s, x, 2.45, 1.9, 1.1, i === 3 ? C.text2 : C.background2);
  textBox(s, d, { x: x + 0.05, y: 2.55, w: 1.8, h: 0.95, fontSize: 12, align: "center", color: i === 3 ? C.background1 : C.text1 });
});
textBox(s, [
  { text: "Gerçek etiketli veri: Samsung CredData. Aynı dosya kopyaları Gitleaks 8.30.1 ve detect-secrets 1.5.0 ile de tarandı.", options: { bullet: true, breakLine: true } },
  { text: "Test repoları taramadan önce SHA-256 sırasıyla seçildi; kod ve araçlar hash ile donduruldu; tek çalıştırma, sonrasında ayar yok.", options: { bullet: true } },
], { x: 0.5, y: 3.8, w: 9, h: 1.2, fontSize: 13, paraSpaceAfter: 6 });
s.addNotes("(~30 sn) Hocamın önerisiyle gerçek etiketli veri kullandım: Samsung CredData. Aynı dosyaları Gitleaks ve detect-secrets ile de taradım. Ara rapora gelen geri bildirim: kuralları önce sabitle, her değişikliği yeni ayrılmış veride ölç. Her sürüm için daha önce görülmemiş 10 repo ayırdım; final sürümde test 657 dosya. Kod ve araçlar hash ile donduruldu, test bir kez çalıştı.");

}
function slide7() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText(`Final test: ${R.input_files} yeni dosya, tek çalıştırma`, { placeholder: "title" });
const tools = [["SecretGuard v0.5 filtreli", "0.5.0 filtered"], ["SecretGuard v0.5 regex+entropi", "0.5.0 regex_entropy"], ["Gitleaks 8.30.1", "gitleaks"], ["detect-secrets 1.5.0", "detect-secrets"]];
const labels = tools.map((t) => t[0]);
s.addChart(pres.charts.BAR, [
  { name: "Precision", labels, values: tools.map((t) => pct(nonPem(t[1]).precision_labeled)) },
  { name: "Recall", labels, values: tools.map((t) => pct(nonPem(t[1]).recall_labeled)) },
  { name: "F1", labels, values: tools.map((t) => pct(nonPem(t[1]).f1_labeled)) },
], {
  objectName: "resultsChart", x: 0.5, y: 1.15, w: 6.0, h: 3.95, barDir: "bar", barGrouping: "clustered",
  chartColors: [HEX.accent4, HEX.accent2, HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9,
  dataLabelFormatCode: "0.0", dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, catAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
  valAxisMinVal: 0, valAxisMaxVal: 100, valAxisLabelFontSize: 9, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: "DDE3E1", size: 0.5 }, catGridLine: { style: "none" },
  showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
  showTitle: true, title: "PEM dışı etiketli satırlar (%)", titleFontSize: 12, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
});
const o4 = nonPem("0.4.0 filtered");
card(s, 6.8, 1.2, 2.7, 3.8, C.background2);
textBox(s, [
  { text: "SecretGuard filtreli", options: { bold: true, color: C.text2, breakLine: true } },
  { text: "Recall yüksek; yanlış alarmların çoğu test verisi ve arayüz metni.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Gitleaks", options: { bold: true, color: C.text2, breakLine: true } },
  { text: "Neredeyse hiç yanlış alarm yok, ama genel parolaların çoğunu kaçırıyor.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "v0.4 → v0.5, aynı dosyalar", options: { bold: true, color: C.text2, breakLine: true } },
  { text: `F1 %${tr((o4.f1_labeled * 100).toFixed(2))} → %${tr((f.f1_labeled * 100).toFixed(2))}: küçük ama gerçek (+${f.tp - o4.tp} TP, ${f.fp - o4.fp} FP)` },
], { x: 6.95, y: 1.35, w: 2.4, h: 3.5, fontSize: 12 });
s.addNotes(`(~50 sn) Sonuç: dondurulmuş sürüm, 657 yeni dosyada tek çalıştırma. Filtreli modumuz gerçek sırların yüzde ${pct(f.recall_labeled)}'ini buluyor; ama precision yüzde ${pct(f.precision_labeled)} — yani yanlış alarm çok, çoğu test verisi ve arayüz metni. Gitleaks'in tersi: neredeyse hiç yanlış alarm yok, ama genel parolaların çoğunu kaçırıyor, recall yüzde ${pct(g.recall_labeled)}. Son değişikliklerim aynı dosyalarda v0.4'e göre F1'i yaklaşık bir puan artırdı; küçük ama gerçek bir kazanç.`);

}
function slide8() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("Final değişiklikleri, aynı girdide ölçüldü", { placeholder: "title" });
const o = nonPem("0.4.0 filtered");
const rows = [
  [{ text: "Filtreli mod, PEM dışı", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "v0.4", options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: "center" } },
   { text: "v0.5", options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: "center" } }],
  ["Doğru pozitif (TP)", String(o.tp), String(f.tp)],
  ["Yanlış pozitif (FP)", String(o.fp), String(f.fp)],
  ["Yanlış negatif (FN)", String(o.fn), String(f.fn)],
  ["F1 (%)", tr((o.f1_labeled * 100).toFixed(2)), tr((f.f1_labeled * 100).toFixed(2))],
].map((r, i) => i === 0 ? r : r.map((c, j) => ({ text: c, options: { align: j ? "center" : "left", fill: { color: i % 2 ? C.background2 : C.background1 } } })));
s.addTable(rows, { objectName: "versionTable", x: 0.5, y: 1.3, w: 4.4, colW: [2.2, 1.1, 1.1], fontSize: 14, color: C.text1, border: { type: "solid", pt: 0.5, color: "DDE3E1" }, rowH: 0.45 });
textBox(s, "Geliştirmede yapılan düzeltmeler", { x: 5.3, y: 1.3, w: 4.2, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
textBox(s, [
  { text: "camelCase adlar: proxyPass, authCode", options: { bullet: true, breakLine: true } },
  { text: "OpenSSL hexkey: / hexsalt: seçenekleri", options: { bullet: true, breakLine: true } },
  { text: "Filtreler: OID, şablon, kendi adını taşıyan sabit, çeviri dosyası, hata tablosu, Go etiketi", options: { bullet: true, breakLine: true } },
  { text: "\"password\" gibi zayıf parolalar yine raporlanır", options: { bullet: true } },
], { x: 5.3, y: 1.75, w: 4.2, h: 2.3, fontSize: 13, paraSpaceAfter: 6 });
card(s, 0.5, 4.15, 9.0, 0.8, C.background2);
textBox(s, "Dürüst yorum: küçük ama tutarlı kazanç (+14 TP, −5 FP). Geliştirme verisinde iyileşme çok daha büyüktü (FP 602 → 506, FN 326 → 241); bu fark, yeni test verisinin neden gerekli olduğunu gösteriyor.", { x: 0.7, y: 4.22, w: 8.6, h: 0.66, fontSize: 13, color: C.text2 });
s.addNotes("Final değişikliklerin etkisini aynı 657 dosyada v0.4 ile ölçtüm. Filtreli modda 14 TP kazandık, 5 FP azaldı; F1 yaklaşık bir puan arttı. Değişiklikleri yalnız 40 geliştirme reposunda yaptım: camelCase adlar, OpenSSL hex seçenekleri ve bir dizi genel filtre. Hiçbir filtre geliştirme verisinde gerçek bir sırrı kaybettirmedi; zayıf parolaları bilerek elemiyoruz. Geliştirme verisinde kazanç çok daha büyüktü; yeni testteki küçük kazanç bize kuralların kısmen o veriye özgü olduğunu gösteriyor. Bu yüzden ayrı test gerekliydi.");

}
function slide9() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("Hâlâ yanıldığı yerler (maskeli örnekler)", { placeholder: "title" });
const ex = [
  ["Yanlış alarm", C.accent3, '{name: "case 3", secret: "[REDACTED]", expectErr: ...}', "Go tablo testi: secret alanındaki sabit, veri setinde F (test verisi). Sözdizimi tek başına test verisini yapılandırmadan ayıramaz."],
  ["Kaçan sır", C.accent6, 'SubjectId = "[REDACTED-GUID]"', "CredData bazı GUID'leri kimlik bilgisi sayıyor. Sır kelimesi yok, entropi normal; hiçbir kural tetiklenmiyor."],
];
ex.forEach(([h, col, code, why], i) => {
  const x = 0.5 + i * 4.6;
  card(s, x, 1.3, 4.4, 3.0, C.background2);
  pill(s, x + 0.2, 1.5, h, col);
  card(s, x + 0.2, 2.0, 4.0, 0.7, C.text2);
  textBox(s, code, { x: x + 0.3, y: 2.07, w: 3.8, h: 0.56, fontSize: 11, color: C.accent1, fontFace: "Courier New", valign: "middle" });
  textBox(s, why, { x: x + 0.2, y: 2.85, w: 4.0, h: 1.35, fontSize: 13 });
});
const re = nonPem("0.5.0 regex_entropy");
textBox(s, `Filtre ve recall dengesi: regex + entropi %${tr(pct(re.recall_labeled))} recall'a ulaşıyor ama ${re.fp - f.fp} yanlış alarm ve incelenecek ${R.secretguard.modes.regex_entropy.unlabeled_predicted_lines} etiketsiz satır daha ekliyor.`, { x: 0.5, y: 4.5, w: 9, h: 0.5, fontSize: 13, color: C.text2 });
s.addNotes("İki maskeli hata örneği; ikisi de geliştirme verisinden, değerler gizli. Birincisi yanlış alarm: Go test tablosunda 'secret' alanına yazılmış sabit. Veri seti bunu test verisi diye F etiketlemiş; sözdizimine bakarak test verisini gerçek yapılandırmadan ayırmak zor ve test klasörlerini topluca elemek gerçek sırları kaçırtır. İkincisi kaçan sır: veri seti bazı GUID'leri kimlik bilgisi saymış, ama sır kelimesi de yüksek entropi de yok. Filtre ile recall arasındaki dengeyi de görüyoruz: entropi modu daha çok yakalıyor ama inceleme yükü çok artıyor.");

}
function slide10() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("LLM kodu: 15 dosyanın 4'ünde kimlik bilgisi var", { placeholder: "title" });
[["15", "Python çıktısı\n5 görev × 3 istek"], ["4", "koda gömülü kimlik\nbilgisi olan dosya"], ["7", "yer tutucu\nsatır"]].forEach(([num, d], i) => {
  const x = 0.5 + i * 1.65;
  card(s, x, 1.3, 1.5, 1.9, i === 1 ? C.text2 : C.background2);
  textBox(s, num, { x, y: 1.35, w: 1.5, h: 0.9, fontSize: 44, bold: true, align: "center", color: i === 1 ? C.accent1 : C.accent2, fontFace: "Cambria" });
  textBox(s, d, { x: x + 0.05, y: 2.25, w: 1.4, h: 0.9, fontSize: 11, align: "center", color: i === 1 ? C.background1 : C.text1 });
});
const ai = (k) => AI.tools[k].summary.hardcoded_candidate.detected_lines;
const aiRows = [
  [{ text: "Bulunan gömülü satır (5 üzerinden)", options: { bold: true, color: C.background1, fill: { color: C.text2 } } }, { text: "", options: { fill: { color: C.text2 } } }],
  ["SecretGuard v0.5 filtreli", String(ai("SecretGuard filtered"))],
  ["detect-secrets", String(ai("detect-secrets"))],
  ["Gitleaks", String(ai("gitleaks"))],
].map((r, i) => i === 0 ? r : r.map((c, j) => ({ text: c, options: { align: j ? "center" : "left", fill: { color: i % 2 ? C.background2 : C.background1 } } })));
s.addTable(aiRows, { objectName: "aiTable", x: 5.6, y: 1.3, w: 3.9, colW: [3.0, 0.9], fontSize: 13, color: C.text1, border: { type: "solid", pt: 0.5, color: "DDE3E1" }, rowH: 0.42 });
textBox(s, "Groq · openai/gpt-oss-20b · istemler sır istemedi · kod çalıştırılmadı. Etiketler tarama öncesi asistan statik incelemesiyle hazırlandı, bağımsız insan etiketi değil. 5/5 bilinen çıktılarda yeniden ölçüm; bağımsız bir sonuç değil.", { x: 0.5, y: 3.55, w: 9.0, h: 0.9, fontSize: 12, color: C.accent4 });
s.addNotes("Üçüncü ek çalışma: Groq üzerinde ücretsiz gpt-oss-20b modeline beş geliştirme görevi verdim, her birini üç kez istedim; 15 Python çıktısı. İstemler sır istemiyordu ve kodlar çalıştırılmadı. 15 dosyanın 4'ünde örnek bir kimlik bilgisi doğrudan koda yazılmıştı. SecretGuard bu 5 satırın hepsini buluyor, Gitleaks hiçbirini bulmuyor. Ama dürüst olmak gerekirse: bu örnekleri daha önce gördüm ve motoru onlardan sonra geliştirdim; bu yüzden 5/5 bağımsız bir sonuç değil, yeniden ölçüm. Etiketleri de bağımsız bir insan değil, tarama öncesi asistan statik incelemesi hazırladı.");

}
function slide11() {
let s = pres.addSlide({ masterName: "DARK", sectionTitle: SECTION });
s.addText("Canlı demo", { placeholder: "title" });
s.addText("1  Demo klasörünü tara: filtreli → 3 maskeli bulgu\n2  Regex'e geç → 8 bulgu: filtreler neden gerekli\n3  CSV indir: yalnız [REDACTED], sır değeri yok", { placeholder: "body" });
s.addNotes("(~1 dk 20 sn) Uygulamaya geçiyorum. [Yol hazır: examples\\demo_methods, yöntem filtreli, Taramayı başlat] Dört sahte dosya var; filtreli mod üç bulgu veriyor. Her satırda dosya, satır, yöntem ve neden yazıyor; değer sütunu her zaman REDACTED. [Yöntemi Regex yap, tekrar tara] Sadece regex sekiz bulgu veriyor: çeviri dosyasındaki 'Password' etiketi, adını taşıyan bir sabit gibi zararsız satırlar da geliyor. Filtrelerin işi bu. [CSV indir, aç] Dışa aktarılan dosyada da değer yok; araç sırrı başka bir yere sızdırmıyor. [Slaytlara dön]");

}
function slide12() {
let s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SECTION });
s.addText("Sonuç", { placeholder: "title" });
const cols = [
  ["Teslim edilen", C.accent2, ["Yerel tarayıcı, 3 yöntem, maskeli dışa aktarım", "Görülmemiş CredData bölümlerinde dondurulmuş testler", "Aynı girdide Gitleaks / detect-secrets", "Arayüz akışı dahil 65 otomatik test"]],
  ["LLM'in yazdığı kod", C.accent1, ["Ücretsiz bir LLM'den 15 çıktı", "4 dosyada gömülü kimlik bilgisi", "SecretGuard 5/5 satır, Gitleaks 0/5", "Bilinen örnekler: yeniden ölçüm"]],
  ["Sınırlar ve dersler", C.accent3, ["Precision ~%59: alarm fazla", "Geliştirmedeki kazanç yeni veride küçüldü", "Git geçmişi ve anahtar doğrulama yok"]],
];
cols.forEach(([h, col, items], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.25, 2.85, 3.2, C.background2);
  textBox(s, h, { x: x + 0.15, y: 1.35, w: 2.5, h: 0.4, fontSize: 17, bold: true, color: col });
  textBox(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })), { x: x + 0.15, y: 1.8, w: 2.6, h: 2.55, fontSize: 13, paraSpaceAfter: 5 });
});
textBox(s, "Kaynaklar: Samsung CredData (github.com/Samsung/CredData) · Gitleaks 8.30.1 · Yelp detect-secrets 1.5.0 · C. E. Shannon, A Mathematical Theory of Communication (1948)", { x: 0.5, y: 4.6, w: 9, h: 0.45, fontSize: 10, color: C.accent4 });
s.addNotes("(~25 sn) Son olarak hocamın üçüncü önerisi: ücretsiz bir LLM'den 15 kod aldım; 4'ü koda bir kimlik bilgisi yazmıştı. SecretGuard bunların hepsini buluyor, Gitleaks hiçbirini; ama bu örnekleri önceden gördüğüm için bağımsız sonuç saymıyorum. Özetle: çalışan, maskeleyen bir araç ve dürüst ölçülmüş sonuçlar. En önemli ders: geliştirme verisindeki kazanç yeni veride küçüldü. Teşekkürler.");

}
function backupDivider() {
let s = pres.addSlide({ masterName: "DARK", sectionTitle: SECTION });
s.addText("Yedek slaytlar", { placeholder: "title" });
s.addText("Sorular için: yönteme göre demo sayıları, v0.4 ve v0.5, hata örnekleri, LLM deneyi, geri bildirim, problem ve kapsam", { placeholder: "body" });
s.addNotes("Sunum burada biter. Aşağıdaki slaytlar yalnız soru gelirse açılır.");
}
// ORDER: 4-minute talk (with live demo) first, details for Q&A after the backup divider.
pres.addSection({ title: "Sunum" });
SECTION = "Sunum";
[slide1, slide3, slide11, slide6, slide7, slide12].forEach((make) => make());
// Backup slides (backupDivider, slide4, slide8, slide9, slide10, slide5, slide2) are no longer
// included: the 5-minute slot has no separate Q&A slides. The functions are kept for reuse.
const out = path.join(__dirname, "SecretGuard_Final_Sunumu.pptx");
pres.writeFile({ fileName: out }).then(async () => { await applyTheme(out, THEME); console.log("Wrote", out); });
