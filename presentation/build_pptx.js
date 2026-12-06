// Builds presentation/Evasion-Proof-Spam-Detection.pptx: the 10-slide talk plus 4 backup slides,
// with word-for-word speaker scripts per team member in the notes (presentationStrategy.md).
// Every number is taken from results/ (5-seed means unless the slide says seed 42).
// Run:  npm install pptxgenjs@3.12.0  then  node presentation/build_pptx.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(__dirname, "Evasion-Proof-Spam-Detection.pptx");
let applyTheme = null;
try { ({ applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js")); } catch (e) { /* optional */ }

const THEME = {
  name: "Spam Evasion",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "14213D", lt1: "FFFFFF", dk2: "4A5568", lt2: "F6F5F0",
    accent1: "1D6FD1", accent2: "F47230", accent3: "8A93A3", accent4: "B5481A",
    accent5: "C9D3E3", accent6: "ECEAE2", hlink: "1D6FD1", folHlink: "4A5568",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.title = "Evasion-Proof Spam Detection";
pres.author = "Abdullah Zain, Mohammed Saeed, Yahya Kahilo, Omar Hamdy, Kareem Atif";
pres.subject = "AASTMT course project, supervised by Prof. Mohamed Elhamahmy";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const W = 13.333, M = 0.6, CW = W - 2 * M;

// ---- layouts -------------------------------------------------------------------------------
const num = { x: W - M - 1, y: 7.0, w: 1, h: 0.3, fontSize: 11, color: C.text2, align: "right" };
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background2 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 0.45, w: CW, h: 0.85,
    fontSize: 34, bold: true, color: C.text1, fontFace: THEME.headFontFace, valign: "middle", margin: 0 },
    text: "Title" } }],
  slideNumber: num,
});
pres.defineSlideMaster({
  title: "DARK", background: { color: C.text1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 1.6, w: CW, h: 1.9,
    fontSize: 48, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "top", margin: 0 },
    text: "Title" } }],
});
pres.defineSlideMaster({
  title: "ACCENT", background: { color: C.accent1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 0.9, w: CW, h: 1.1,
    fontSize: 48, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "middle", margin: 0 },
    text: "Title" } }],
  slideNumber: { ...num, color: C.background1 },
});

// ---- helpers -------------------------------------------------------------------------------
const shadow = () => ({ type: "outer", color: "14213D", opacity: 0.12, blur: 6, offset: 2, angle: 90 });
function card(s, x, y, w, h, name) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: C.background1 },
    line: { color: "DEDBD0", width: 1 }, shadow: shadow(), objectName: name });
}
function text(s, t, o) { s.addText(t, { isTextBox: true, margin: 0, color: C.text2, fontSize: 16, valign: "top", ...o }); }
function owner(s, t, x, y, w) { text(s, t, { x, y, w, h: 0.3, fontSize: 13, bold: true, color: C.accent1 }); }
function head(s, t, x, y, w) { text(s, t, { x, y, w, h: 0.45, fontSize: 22, bold: true, color: C.text1, fontFace: THEME.headFontFace }); }
function mono(s, t, x, y, w, h, size = 15) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: C.accent6 }, line: { type: "none" } });
  text(s, t, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: h - 0.24, fontFace: "Courier New", fontSize: size, color: C.text1, valign: "middle" });
}
const notes = (s, who, secs, script, extra = "") =>
  s.addNotes(`SPEAKER: ${who} (about ${secs} seconds)\n\n${script}${extra ? "\n\n" + extra : ""}`);

// ============================================================================================
// 1. Title
pres.addSection({ title: "The question" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "The question" });
s.addText("Evasion-Proof Spam Detection", { placeholder: "title" });
text(s, "Can small edits that a person barely notices fool a spam filter? And can we stop them?",
  { x: M, y: 3.55, w: 10.5, h: 1.0, fontSize: 24, color: C.accent5 });
text(s, "Abdullah Zain · Mohammed Saeed · Yahya Kahilo · Omar Hamdy · Kareem Atif",
  { x: M, y: 5.75, w: CW, h: 0.4, fontSize: 18, color: C.background1, bold: true });
text(s, "AASTMT · Supervised by Prof. Mohamed Elhamahmy · Project 21 (SMS Spam Detection), extended",
  { x: M, y: 6.2, w: CW, h: 0.4, fontSize: 16, color: C.accent5 });
notes(s, "Mohammed Saeed", 20,
  "Good evening. We are Abdullah Zain, Mohammed Saeed, Yahya Kahilo, Omar Hamdy and Kareem Atif. " +
  "Our project starts from Project 21, SMS spam detection with Naive Bayes. We built it fully, and then " +
  "asked one more question: what happens when the spammer fights back? Can small edits that a person " +
  "barely notices fool the filter, and can we stop them?");

// 2. One message, one rewrite
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "The question" });
s.addText("One spam message, one small rewrite", { placeholder: "title" });
const colW = (CW - 0.5) / 2;
text(s, "ORIGINAL", { x: M, y: 1.65, w: colW, h: 0.3, fontSize: 13, bold: true, charSpacing: 1 });
text(s, "ATTACKED", { x: M + colW + 0.5, y: 1.65, w: colW, h: 0.3, fontSize: 13, bold: true, charSpacing: 1 });
mono(s, "Mobile Club: Choose any of the top quality items for your mobile. 7cfca1a", M, 2.0, colW, 1.5);
mono(s, "Мobile Club: Prefer any of the top quality point for your m.o.b.i.l.e. 7cfca1a den saw times dad dreams morning forgot sleep gud pay",
  M + colW + 0.5, 2.0, colW, 2.1);
text(s, "Naive Bayes: SPAM (score +7.2)", { x: M, y: 3.65, w: colW, h: 0.45, fontSize: 20, bold: true, color: C.text1 });
text(s, "Naive Bayes: HAM (score −53.5)", { x: M + colW + 0.5, y: 4.25, w: colW, h: 0.45, fontSize: 20, bold: true, color: C.accent4 });
text(s, [
  { text: "What changed: ", options: { bold: true, color: C.text1 } },
  { text: "the first “М” is Cyrillic; “m.o.b.i.l.e” is dotted; two words are synonyms; ten everyday words are appended. A person still reads the same advert." },
], { x: M, y: 5.4, w: CW, h: 0.8, fontSize: 17 });
text(s, "Real message and real scores, from results/attack_samples_seed42.csv. Positive score = spam.",
  { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 11 });
notes(s, "Mohammed Saeed", 30,
  "Here is one real spam message from our test set. On the left, the original: our Naive Bayes model says " +
  "spam, with a score of plus seven. Positive means spam. On the right, the same message after our attack. " +
  "The first letter M is a Cyrillic letter that looks identical, the word mobile has dots between the letters, " +
  "two words are replaced by synonyms, and ten ordinary chat words are added at the end. A person still reads " +
  "the same advert. The model now says ham, with a score of minus fifty-three. That is the problem we studied.",
  "If asked what the score is: Naive Bayes' log-odds of spam versus ham; above zero means spam.");

// 3. Baseline
pres.addSection({ title: "What we built" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we built" });
s.addText("The professor’s Project 21, in full", { placeholder: "title" });
const c3 = (CW - 0.6) / 3;
const base3 = [
  ["Data", "5,574 SMS", "747 spam (13.4%). Stratified 80/20 split: 4,459 train, 1,115 test. Lower-case, punctuation stripped, stop words removed."],
  ["Omar · Yahya · Abdullah", "Three models", "Multinomial Naive Bayes (alpha 0.1, the brief’s model), Logistic Regression and a linear SVM. Settings chosen on training data only."],
  ["The trap", "86.6% for free", "Always answering “ham” is already 86.6% accurate and catches no spam. So we judge by spam recall: the share of spam caught."],
];
base3.forEach(([o, h, b], i) => {
  const x = M + i * (c3 + 0.3);
  card(s, x, 1.6, c3, 2.65, `card-${i}`);
  owner(s, o, x + 0.3, 1.85, c3 - 0.6); head(s, h, x + 0.3, 2.2, c3 - 0.6);
  text(s, b, { x: x + 0.3, y: 2.75, w: c3 - 0.6, h: 1.4, fontSize: 15 });
});
[["98.6%", "NB accuracy · recall 0.93"], ["97.9%", "LR accuracy · recall 0.93"], ["98.5%", "SVM accuracy · recall 0.90"]].forEach(([n, l], i) => {
  const x = M + i * (c3 + 0.3);
  text(s, n, { x, y: 4.6, w: c3, h: 1.0, fontSize: 60, bold: true, color: C.text1, fontFace: THEME.headFontFace });
  text(s, l, { x, y: 5.65, w: c3, h: 0.4, fontSize: 16 });
});
text(s, "Seed-42 split, as in the brief.", { x: M, y: 6.95, w: 6, h: 0.3, fontSize: 11 });
notes(s, "Omar Hamdy", 50,
  "First, the assignment itself. We followed the Project 21 brief: the SMS Spam Collection, 5,574 messages, " +
  "13.4 percent spam. We lower-case the text, strip punctuation, remove stop words, and use a stratified " +
  "80/20 split: 4,459 messages for training and 1,115 for testing. The required model is Multinomial Naive " +
  "Bayes with alpha 0.1. We also trained Logistic Regression and a linear SVM, to see whether the results " +
  "depend on the model. Naive Bayes reaches 98.6 percent accuracy. But careful: 86.6 percent of the messages " +
  "are ham, so a model that always says ham is already 86.6 percent accurate and catches no spam at all. " +
  "That is why from now on we measure spam recall: the share of spam the model catches. Clean, our models " +
  "catch about nine in ten.",
  "If asked: Cohen's kappa for NB is 0.937; the majority baseline has kappa 0.");

// 4. Attacks
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we built" });
s.addText("Three attacks, all readable", { placeholder: "title" });
const att = [
  ["A1 · Abdullah Zain", "Disguise", "Change letters inside the spam words.", "FREE → FRЕE (Cyrillic Е)\nclaim → cl4im\ntext → t.e.x.t", "The model has never seen these words, so it ignores them."],
  ["A2 · Omar Hamdy", "Good words", "Append ten everyday chat words.", "… mobile. 7cfca1a havent guy\nda pa bed afternoon wif", "Each adds evidence for “ham”; together they outvote the spam words."],
  ["A3 · Yahya Kahilo", "Synonyms", "Swap up to two words for synonyms, picking the swap that lowers the score most.", "Choose → Prefer\nitems → point", "Black-box: it only sees the score, about 188 queries per message."],
];
att.forEach(([o, h, d, ex, why], i) => {
  const x = M + i * (c3 + 0.3);
  card(s, x, 1.6, c3, 4.95, `attack-${i}`);
  owner(s, o, x + 0.3, 1.85, c3 - 0.6); head(s, h, x + 0.3, 2.2, c3 - 0.6);
  text(s, d, { x: x + 0.3, y: 2.75, w: c3 - 0.6, h: 0.8, fontSize: 15 });
  mono(s, ex, x + 0.3, 3.6, c3 - 0.6, 1.35, 14);
  text(s, why, { x: x + 0.3, y: 5.15, w: c3 - 0.6, h: 1.2, fontSize: 15, color: C.text1 });
});
text(s, "All three change spam only, keep it readable, and use strengths fixed before the final runs (A1: 60% of target words, A2: 10 words, A3: 2 swaps).",
  { x: M, y: 6.75, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Abdullah Zain, then Omar Hamdy, then Yahya Kahilo", 75,
  "ABDULLAH (A1): I am Abdullah. My attack, A1, disguises the spam words. FREE gets a Cyrillic E, claim " +
  "becomes cl4im, text becomes t.e.x.t. A person reads the same word, but the model has never seen these new " +
  "words in training, so it simply ignores them: the spam evidence disappears. It changes 60 percent of the " +
  "most typical spam words.\n\n" +
  "OMAR (A2): My attack, A2, does the opposite: it adds ten ordinary chat words at the end, words like da, bed and " +
  "afternoon. Each of these words is evidence for normal chat, so together they outvote the spam words. " +
  "This hits Naive Bayes hardest, because Naive Bayes adds up the evidence word by word.\n\n" +
  "YAHYA (A3): I am Yahya. My attack, A3, swaps up to two words for synonyms from WordNet, choosing whichever " +
  "swap lowers the spam score most. It is a black-box attack: it never looks inside the model, it only asks " +
  "for the score, about 188 times per message. All three attacks change only spam, keep it readable, and their " +
  "strengths were fixed before we ran the final experiments.",
  "The combined attack applies A1, then A3, then A2.");

// 5. Damage
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we built" });
s.addText("Spam recall collapses under the combined attack", { placeholder: "title" });
const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.dk2, fontSize: 14, fill: { color: HEX.lt2 } } });
const cell = (t, o = {}) => ({ text: t, options: { fontSize: 18, color: HEX.dk1, ...o } });
const hit = (t) => cell(t, { bold: true, color: HEX.accent4 });
s.addTable([
  [hdr("Model"), hdr("Clean"), hdr("A1 disguise"), hdr("A2 good words"), hdr("A3 synonyms"), hdr("All three")],
  [cell("Naive Bayes"), cell("0.929"), cell("0.914"), hit("0.379"), cell("0.824"), hit("0.090")],
  [cell("Logistic Regression"), cell("0.926"), cell("0.867"), cell("0.568"), cell("0.797"), hit("0.042")],
  [cell("Linear SVM"), cell("0.894"), cell("0.812"), cell("0.517"), cell("0.705"), hit("0.030")],
], { x: M, y: 1.6, w: CW, colW: [3.1, 1.6, 1.85, 1.95, 1.85, 1.783], rowH: 0.55, border: { type: "solid", pt: 0.75, color: "DEDBD0" },
  align: "left", valign: "middle", fontFace: "Calibri", margin: [0.06, 0.15, 0.06, 0.15] });
text(s, "From 9 in 10 to under 1 in 10", { x: M, y: 4.25, w: 6.5, h: 0.8, fontSize: 34, bold: true, color: C.accent4, fontFace: THEME.headFontFace });
text(s, "spam caught, clean vs all three attacks, no defense", { x: M, y: 5.05, w: 6.5, h: 0.4, fontSize: 16 });
text(s, [{ text: "Good words hurt Naive Bayes most ", options: { bold: true, color: C.text1 } },
  { text: "(0.379): it adds up evidence word by word, so enough “ham” words outvote the spam words." }],
  { x: 7.6, y: 4.3, w: CW - 7.0, h: 1.3, fontSize: 17 });
text(s, "Spam recall, mean of 5 random splits (seeds 42, 1, 2, 3, 4). Bold orange = worst cells. Source: results/summary_ci.csv.",
  { x: M, y: 6.95, w: 11, h: 0.3, fontSize: 11 });
notes(s, "Yahya Kahilo", 40,
  "Here is the damage, averaged over five random splits. Clean, the models catch about nine in ten spam " +
  "messages. Each attack alone hurts; good words are the strongest single attack, and Naive Bayes falls to " +
  "38 percent. But look at the last column: with all three attacks combined, Naive Bayes catches 9 percent, " +
  "Logistic Regression 4 percent and the SVM 3 percent. From nine in ten to under one in ten.",
  "If asked: the attack success rate is 90 to 97 percent; under the combined attack NB's ROC-AUC drops to 0.305 (seed 42), worse than chance.");

// 6. Defenses
pres.addSection({ title: "Defenses and limits" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Defenses and limits" });
s.addText("Undo the disguise, then train on attacks", { placeholder: "title" });
const c2 = (CW - 0.4) / 2;
[
  ["D1 · Kareem Atif", "Normalizer", "Before the model reads a message: look-alike letters back to Latin, dotted letters joined, number-for-letter swaps undone, but only when the result is a word seen in training.",
    "FRЕE → free · cl4im → claim", "Undoes almost all of A1, at zero cost on clean data. Useless against A2 and A3: they use real words."],
  ["D2 · Kareem Atif", "Adversarial training", "Attack copies of the training spam with A1, A2 and A3, label them spam, and retrain. Test messages are never touched.",
    "train = train + attacked spam copies", "Fixes A2 and most of the combined attack. D1 + D2 together work best."],
].forEach(([o, h, d, ex, res], i) => {
  const x = M + i * (c2 + 0.4);
  card(s, x, 1.6, c2, 4.95, `defense-${i}`);
  owner(s, o, x + 0.35, 1.85, c2 - 0.7); head(s, h, x + 0.35, 2.2, c2 - 0.7);
  text(s, d, { x: x + 0.35, y: 2.8, w: c2 - 0.7, h: 1.3, fontSize: 16 });
  mono(s, ex, x + 0.35, 4.2, c2 - 0.7, 0.7, 15);
  text(s, res, { x: x + 0.35, y: 5.15, w: c2 - 0.7, h: 1.1, fontSize: 16, bold: true, color: C.text1 });
});
notes(s, "Kareem Atif", 45,
  "I am Kareem; I worked on the defenses. The first, D1, is a normalizer. Before the model reads a message, " +
  "it turns look-alike letters back into normal letters, joins dotted letters and undoes number-for-letter " +
  "swaps, but only when the result is a word seen in training, so normal SMS slang like 2nite stays untouched. " +
  "It undoes almost all of attack A1 and costs nothing on clean messages. But it cannot help against A2 and A3, " +
  "because they use real words. So the second defense, D2, is adversarial training: we make attacked copies of " +
  "the training spam with all three attacks, label them spam, and retrain. We never use the test messages, so " +
  "there is no leakage.",
  "If asked: the A3 training copies are made against a model trained on clean data; D2 uses a different random seed from the test attacks.");

// 7. Recovery (native chart)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Defenses and limits" });
s.addText("D1 + D2 wins back most of the spam", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Clean, no defense", labels: ["Naive Bayes", "Logistic Regression", "Linear SVM"], values: [0.929, 0.926, 0.894] },
  { name: "All three attacks, no defense", labels: ["Naive Bayes", "Logistic Regression", "Linear SVM"], values: [0.090, 0.042, 0.030] },
  { name: "All three attacks, D1 + D2", labels: ["Naive Bayes", "Logistic Regression", "Linear SVM"], values: [0.809, 0.838, 0.835] },
], { x: M, y: 1.45, w: CW, h: 5.1, barDir: "bar", barGrouping: "clustered", barGapWidthPct: 60,
  chartColors: [HEX.accent3, HEX.accent2, HEX.accent1], catAxisOrientation: "maxMin",
  valAxisMinVal: 0, valAxisMaxVal: 1, valAxisLabelFormatCode: "0%", dataLabelFormatCode: "0.000",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 13, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 16, catAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontSize: 12, valAxisLabelColor: HEX.dk2, valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: "DEDBD0", size: 0.5 }, catGridLine: { style: "none" },
  showLegend: true, legendPos: "t", legendFontSize: 14, legendColor: HEX.dk2, legendFontFace: "+mn-lt",
  showTitle: false, objectName: "recovery-chart" });
text(s, "Spam recall, mean of 5 random splits. Not luck: McNemar tests are significant in 5 of 5 splits for every model (Holm-corrected).",
  { x: M, y: 6.75, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Mohammed Saeed", 30,
  "With both defenses together, under the full combined attack, the models catch 81, 84 and 83 percent of " +
  "spam again. We checked that this is not luck: we repeated everything on five random splits, and a McNemar " +
  "test, which compares the two models on the same messages, is significant in all five splits for every " +
  "model. Logistic Regression and the SVM lose nothing on clean messages.",
  "Grey = clean, orange = attacked, blue = attacked but defended. 95% confidence intervals are in results/summary_ci.csv.");

// 8. Limits
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Defenses and limits" });
s.addText("Two honest limits", { placeholder: "title" });
[
  ["Leave-one-attack-out", "0.611 → 0.450", "Logistic Regression’s recall under A2 when D2 is trained on A1 and A3 only (seed 42). Training on the other attacks made it worse. Adversarial training protects against attacks it has seen, not new ones."],
  ["Clean cost for Naive Bayes", "−1.5 points", "NB’s clean accuracy with D1 + D2 (± 0.4 over 5 splits). Inside our 2-point budget, but real (McNemar, Holm p = 0.025). Spam copies full of ham words teach NB that those words also mean spam."],
].forEach(([o, n, b], i) => {
  const x = M + i * (c2 + 0.4);
  card(s, x, 1.6, c2, 4.4, `limit-${i}`);
  owner(s, o, x + 0.35, 1.85, c2 - 0.7);
  text(s, n, { x: x + 0.35, y: 2.25, w: c2 - 0.7, h: 1.1, fontSize: 54, bold: true, color: C.accent4, fontFace: THEME.headFontFace });
  text(s, b, { x: x + 0.35, y: 3.55, w: c2 - 0.7, h: 2.2, fontSize: 16 });
});
text(s, "Logistic Regression and the linear SVM pay no clean cost. Sources: results/loao_seed42.csv, results/clean_cost_ci.csv, results/mcnemar_summary.csv.",
  { x: M, y: 6.6, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Kareem Atif", 35,
  "Two honest limits. First: adversarial training only protects against attacks it has seen. When we trained " +
  "it without the good-words attack, Logistic Regression caught 45 percent of good-words spam instead of 61 " +
  "percent: worse than no defense at all. Second: Naive Bayes pays a price. With the defenses it is about 1.5 " +
  "points less accurate on normal traffic. That is inside our 2-point budget, but it is real and statistically " +
  "significant.",
  "Say this plainly: it is the slide that makes the work credible. Naive Bayes with A2 held out shows the same pattern (0.443 → 0.456).");

// 9. Demo
pres.addSection({ title: "Demo and close" });
s = pres.addSlide({ masterName: "ACCENT", sectionTitle: "Demo and close" });
s.addText("Live demo: watch it happen", { placeholder: "title" });
text(s, [
  { text: "Pick a spam message: every model says SPAM.", options: { bullet: { type: "number" }, breakLine: true } },
  { text: "Apply all three attacks: Naive Bayes now says HAM, fooled.", options: { bullet: { type: "number" }, breakLine: true } },
  { text: "With D1 + D2 on, the defended model says SPAM again.", options: { bullet: { type: "number" } } },
], { x: M, y: 2.4, w: 10.5, h: 2.4, fontSize: 26, color: C.background1, paraSpaceAfter: 14 });
text(s, "Presented by Abdullah Zain · streamlit run demo/app.py · backup: demo/demo.mp4",
  { x: M, y: 6.3, w: CW - 1.2, h: 0.4, fontSize: 16, color: C.background1 });
notes(s, "Abdullah Zain", 60,
  "Now the live demo. This app uses our real trained models; every score is computed live. I pick the prize " +
  "message and Naive Bayes, with both defenses on. With no attack, frame one: the marker is far on the spam " +
  "side of the yellow line. Spam, caught. Now I apply all three attacks. The circled words are the changes. " +
  "Frame two: the marker slides across the line: ham, the filter is fooled. These blue bars are the added chat " +
  "words that pulled it over. Frame three is the defended model: spam, caught again.",
  "BEFORE THE TALK: open the app, select Prize jackpot / Naive Bayes / Both, and click once so the models are loaded. " +
  "If anything fails, play demo/demo.mp4 and move on. Never debug live.");

// 10. Takeaways
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Demo and close" });
s.addText("Takeaways", { placeholder: "title", y: 0.7, h: 0.9, fontSize: 40 });
[
  "Bag-of-words spam filters are about 98% accurate and still easy to fool with readable edits.",
  "Normalization plus adversarial training recovers most of the loss: recall 0.03–0.09 back to 0.81–0.84.",
  "That protection covers only the attacks we trained on. “Evasion-proof” is a question, not a promise.",
].forEach((t, i) => {
  const y = 1.95 + i * 1.25;
  text(s, String(i + 1), { x: M, y, w: 0.8, h: 0.9, fontSize: 44, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
  text(s, t, { x: M + 1.0, y: y + 0.08, w: CW - 1.0, h: 1.0, fontSize: 24, color: C.background1 });
});
text(s, "Questions? Each of us answers for our own part.  ·  github.com/ZGxED/Spam-Evasion",
  { x: M, y: 6.3, w: CW, h: 0.45, fontSize: 18, color: C.accent5 });
notes(s, "Mohammed Saeed", 20,
  "To sum up: bag-of-words spam filters are about 98 percent accurate, and still easy to fool with readable " +
  "edits. Normalization plus adversarial training wins most of it back. But that protection covers only the " +
  "attacks we trained on, so evasion-proof is a question, not a promise. Thank you. Each of us can answer " +
  "questions about our own part.",
  "Q&A routing: Naive Bayes, A2, data → Omar. Logistic Regression, A3 → Yahya. SVM, A1, the app → Abdullah. " +
  "Defenses → Kareem. Statistics, design, limits → Mohammed. Answer in two sentences, then stop. Never guess a number.");

// ============================================================================================
// Backup slides (show only when a question needs them)
pres.addSection({ title: "Backup for questions" });

// B1. Project 21 tables
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Backup for questions" });
s.addText("Backup: Naive Bayes, Project 21 evaluation", { placeholder: "title" });
s.addImage({ path: path.join(ROOT, "results", "cm_nb.png"), x: M, y: 1.55, w: 5.2, h: 4.4, sizing: { type: "contain", w: 5.2, h: 4.4 },
  altText: "Naive Bayes confusion matrix on the test set: 960 ham correct, 6 ham flagged as spam, 10 spam missed, 139 spam caught" });
s.addTable([
  [hdr("Class"), hdr("Precision"), hdr("Recall"), hdr("F1"), hdr("Support")],
  [cell("Ham", { fontSize: 16 }), cell("0.990", { fontSize: 16 }), cell("0.994", { fontSize: 16 }), cell("0.992", { fontSize: 16 }), cell("966", { fontSize: 16 })],
  [cell("Spam", { fontSize: 16 }), cell("0.959", { fontSize: 16 }), cell("0.933", { fontSize: 16 }), cell("0.946", { fontSize: 16 }), cell("149", { fontSize: 16 })],
], { x: 6.3, y: 1.7, w: 6.433, colW: [1.4, 1.3, 1.2, 1.2, 1.333], rowH: 0.5, border: { type: "solid", pt: 0.75, color: "DEDBD0" }, valign: "middle", margin: [0.05, 0.12, 0.05, 0.12] });
text(s, [
  { text: "Accuracy 0.986 · Cohen’s κ 0.937 · ROC-AUC 0.987", options: { bold: true, color: C.text1, breakLine: true } },
  { text: "Majority baseline (always ham): accuracy 0.866, κ 0, no spam caught.", options: { breakLine: true } },
  { text: "Class priors learned (fit_prior=True): ham 0.866, spam 0.134. Vocabulary: 3,348 words.", options: { breakLine: true } },
  { text: "Top spam words: claim, prize, 150p, tone, 18. Top ham words: gt, lt, da, lor, later." },
], { x: 6.3, y: 3.5, w: 6.433, h: 2.4, fontSize: 15, paraSpaceAfter: 8 });
text(s, "Seed-42 test set (1,115 messages). Sources: results/compendium_*.csv, results/top_features.csv, results/nb_attributes.csv.",
  { x: M, y: 6.95, w: 11, h: 0.3, fontSize: 11 });
notes(s, "Omar Hamdy (only if asked)", 30,
  "Show this if the professor asks for the Project 21 tables. Naive Bayes misses 10 of 149 spam messages and " +
  "wrongly flags 6 of 966 ham messages. Precision 0.96 and recall 0.93 for spam. The gt and lt ham words are " +
  "HTML leftovers in the dataset.");

// B2. Damage vs strength
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Backup for questions" });
s.addText("Backup: damage grows with attack strength", { placeholder: "title" });
s.addImage({ path: path.join(ROOT, "results", "damage_vs_strength.png"), x: M, y: 1.5, w: CW, h: 5.1, sizing: { type: "contain", w: CW, h: 5.1 },
  altText: "Spam recall of the undefended models as each attack gets stronger: three panels for A1, A2 and A3" });
text(s, "Undefended models, seed 42. The strengths used everywhere else (A1 0.6, A2 10 words, A3 2 swaps) are the middle values, fixed before the final runs.",
  { x: M, y: 6.7, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Mohammed Saeed (only if asked)", 30,
  "Show this if asked whether we tuned the attacks to look dramatic. We did not: we fixed the middle strength " +
  "of each sweep before the final runs. The full sweep shows the trend: more strength, more damage. Good words " +
  "at 20 words leave Naive Bayes almost blind.");

// B3. Statistics
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Backup for questions" });
s.addText("Backup: how we know it is not luck", { placeholder: "title" });
[
  ["5 random splits", "Seeds 42, 1, 2, 3, 4: five different stratified 80/20 splits. Every number is a mean with a 95% confidence interval: mean ± 2.776 × sd / √5 (t with 4 degrees of freedom)."],
  ["McNemar test", "Compares two classifiers on the same messages using only their disagreements: b = undefended right, defended wrong; c = the reverse. The right paired test for classifiers (Dietterich, 1998)."],
  ["Holm correction", "45 comparisons on seed 42, so some would look significant by luck. Holm adjusts the p-values for that. NB’s clean cost: b = 23 vs c = 5, Holm p = 0.025."],
].forEach(([h, b], i) => {
  const x = M + i * (c3 + 0.3);
  card(s, x, 1.6, c3, 4.6, `stats-${i}`);
  head(s, h, x + 0.3, 1.9, c3 - 0.6);
  text(s, b, { x: x + 0.3, y: 2.5, w: c3 - 0.6, h: 3.5, fontSize: 16 });
});
text(s, "Sources: results/summary_ci.csv, results/mcnemar.csv, results/mcnemar_summary.csv.", { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 11 });
notes(s, "Mohammed Saeed (only if asked)", 40,
  "Show this if asked about the statistics. One split can be lucky, so we used five. A t-test on two accuracies " +
  "ignores that both models saw the same messages; McNemar uses the paired disagreements. Because we ran many " +
  "tests, we applied the Holm correction. The defense gains survive it, in every split.");

// B4. Leave-one-attack-out
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Backup for questions" });
s.addText("Backup: leave-one-attack-out", { placeholder: "title" });
const L = [
  ["Naive Bayes", "A1", "0.913", "0.946", "0.953"], ["Naive Bayes", "A2", "0.443", "0.456", "0.926"], ["Naive Bayes", "A3", "0.812", "0.799", "0.832"],
  ["Logistic Regression", "A1", "0.872", "0.893", "0.919"], ["Logistic Regression", "A2", "0.611", "0.450", "0.919"], ["Logistic Regression", "A3", "0.826", "0.839", "0.859"],
  ["Linear SVM", "A1", "0.839", "0.893", "0.913"], ["Linear SVM", "A2", "0.523", "0.557", "0.913"], ["Linear SVM", "A3", "0.732", "0.785", "0.826"],
];
s.addTable([[hdr("Model"), hdr("Held-out attack"), hdr("No defense"), hdr("D2 without it"), hdr("D2 with all three")],
  ...L.map((r) => r.map((t, j) => (r[1] === "A2" && j >= 2 && j <= 3 ? hit(t) : cell(t, { fontSize: 15 })))).map((r) => r.map((c) => ({ ...c, options: { ...c.options, fontSize: 15 } })))],
  { x: M, y: 1.5, w: CW, colW: [3.4, 2.2, 2.0, 2.2, 2.333], rowH: 0.44, border: { type: "solid", pt: 0.75, color: "DEDBD0" }, valign: "middle", margin: [0.04, 0.15, 0.04, 0.15] });
text(s, "Spam recall under the held-out attack, seed 42. Without A2 in training, D2 barely helps against A2, and makes Logistic Regression worse. Source: results/loao_seed42.csv.",
  { x: M, y: 6.65, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Kareem Atif (only if asked)", 30,
  "Show this if asked how we tested generalization. Each row trains D2 without one attack and tests on that " +
  "attack. For disguise and synonyms there is a small gain, but for good words there is almost none, and " +
  "Logistic Regression gets worse. Adversarial training protects against what it has seen.");

// ---- write ---------------------------------------------------------------------------------
pres.writeFile({ fileName: OUT }).then(async () => {
  if (applyTheme) await applyTheme(OUT, THEME);
  console.log("wrote " + OUT + (applyTheme ? " (theme applied)" : " (theme NOT applied)"));
});
