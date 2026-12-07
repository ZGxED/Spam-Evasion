// Builds presentation/Evasion-Proof-Spam-Detection.pptx in the team's running order:
//   Part 1 Mohammed: problem and attacks · Part 2 Kareem: defenses and live demo ·
//   Part 3 models: Omar (Naive Bayes), Yahya (Logistic Regression), Abdullah (SVM), 2 slides each ·
//   Part 4 Mohammed: evaluation and close · then backup slides.
// Word-for-word speaker scripts are in the notes (presentationStrategy.md).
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
const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.dk2, fontSize: 14, fill: { color: HEX.lt2 } } });
const cell = (t, o = {}) => ({ text: t, options: { fontSize: 18, color: HEX.dk1, ...o } });
const hit = (t) => cell(t, { bold: true, color: HEX.accent4 });
const notes = (s, who, secs, script, extra = "") =>
  s.addNotes(`SPEAKER: ${who} (about ${secs} seconds)\n\n${script}${extra ? "\n\n" + extra : ""}`);

// ============================================================================================
// PART 1 · Mohammed Saeed: the problem and the attacks
pres.addSection({ title: "1 · Problem and attacks (Mohammed)" });
const P1 = "1 · Problem and attacks (Mohammed)";
let s = pres.addSlide({ masterName: "DARK", sectionTitle: P1 });
s.addText("Evasion-Proof Spam Detection", { placeholder: "title" });
text(s, "Can small edits that a person barely notices fool a spam filter? And can we stop them?",
  { x: M, y: 3.55, w: 10.5, h: 1.0, fontSize: 24, color: C.accent5 });
text(s, "Abdullah Zain · Mohammed Saeed · Yahya Kahilo · Omar Hamdy · Kareem Atif",
  { x: M, y: 5.75, w: CW, h: 0.4, fontSize: 18, color: C.background1, bold: true });
text(s, "Arab Academy for Science, Technology and Maritime Transport (AASTMT) · Supervised by Prof. Mohamed Elhamahmy",
  { x: M, y: 6.2, w: CW, h: 0.4, fontSize: 16, color: C.accent5 });
notes(s, "Mohammed Saeed", 15,
  "Good evening. We are Abdullah Zain, Mohammed Saeed, Yahya Kahilo, Omar Hamdy and Kareem Atif. " +
  "Our project asks a simple question: can a spammer fool an SMS spam filter with small edits that a " +
  "person barely notices, and if so, can we stop it?");

// 2. The problem
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P1 });
s.addText("Spam filters look excellent, but they only count words", { placeholder: "title" });
text(s, "98.6%", { x: M, y: 1.65, w: 5.2, h: 1.5, fontSize: 80, bold: true, color: C.text1, fontFace: THEME.headFontFace });
text(s, "of test messages classified correctly by our Naive Bayes filter, and about 9 in 10 spam messages caught",
  { x: M, y: 3.25, w: 5.0, h: 0.9, fontSize: 18 });
text(s, "We built three classic filters: Naive Bayes, Logistic Regression and a linear SVM, trained on 5,574 real SMS messages.",
  { x: M, y: 4.4, w: 5.0, h: 1.0, fontSize: 16, color: C.text1 });
card(s, 6.3, 1.6, 6.433, 4.9, "how-it-decides");
owner(s, "HOW THEY DECIDE", 6.65, 1.9, 5.7);
text(s, "Each known word pushes a score toward spam or toward chat. Words the filter never saw are ignored. Above 0 means spam.",
  { x: 6.65, y: 2.3, w: 5.75, h: 1.0, fontSize: 16 });
mono(s, "claim  +7.8    later  −6.0\nprize  +7.6    lunch  −4.8\nfree   +2.3    home   −3.8", 6.65, 3.4, 5.75, 1.35, 16);
text(s, [{ text: "The weakness: ", options: { bold: true, color: C.text1 } },
  { text: "change the words and you change the verdict, without changing what a person reads." }],
  { x: 6.65, y: 5.0, w: 5.75, h: 1.0, fontSize: 17 });
text(s, "Real Naive Bayes word pushes (seed-42 training data). Accuracy on the 1,115-message test set.",
  { x: M, y: 6.95, w: 10, h: 0.3, fontSize: 11 });
notes(s, "Mohammed Saeed", 40,
  "Spam filters like these look excellent. Our Naive Bayes filter classifies 98.6 percent of test messages " +
  "correctly and catches about nine in ten spam messages. We built three classic filters: Naive Bayes, " +
  "Logistic Regression and a linear SVM; my teammates will explain each one later. They all work the same " +
  "basic way: every known word pushes a score toward spam or toward normal chat. Claim and prize push " +
  "strongly toward spam; later and lunch push toward chat. Words the filter has never seen are simply " +
  "ignored. If the total is above zero, it is spam. And that is the weakness: the filter reads words, not " +
  "meaning. Change the words, and you can change the verdict, while a person still reads the same message.");

// 3. One message, one rewrite
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P1 });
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
text(s, "A real message from our test set with real scores. Positive score = spam. HAM = normal message.",
  { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 11 });
notes(s, "Mohammed Saeed", 30,
  "Here is a real spam message from our test set. On the left, the original: Naive Bayes says spam, with a " +
  "score of plus seven. On the right, the same message after our attack. The first M is a Cyrillic letter " +
  "that looks identical, the word mobile has dots between its letters, two words are replaced by synonyms, " +
  "and ten everyday chat words are added at the end. A person still reads the same advert. The filter now " +
  "says ham, a normal message, with a score of minus fifty-three. These are the three attacks we built.");

// 4. Attacks
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P1 });
s.addText("Three attacks, all readable", { placeholder: "title" });
const c3 = (CW - 0.6) / 3;
const att = [
  ["ATTACK 1 · built by Abdullah", "Disguise", "Change letters inside the spam words.", "FREE → FRЕE (Cyrillic Е)\nclaim → cl4im\ntext → t.e.x.t", "The filter has never seen these words, so it ignores them: the spam evidence disappears."],
  ["ATTACK 2 · built by Omar", "Good words", "Append ten everyday chat words.", "… mobile. 7cfca1a havent guy\nda pa bed afternoon wif", "Each one pushes toward chat; together they outvote the spam words."],
  ["ATTACK 3 · built by Yahya", "Synonyms", "Swap up to two words for synonyms, keeping the swap that lowers the score most.", "Choose → Prefer\nitems → point", "Black-box: it only sees the score, about 188 tries per message."],
];
att.forEach(([o, h, d, ex, why], i) => {
  const x = M + i * (c3 + 0.3);
  card(s, x, 1.6, c3, 4.95, `attack-${i}`);
  owner(s, o, x + 0.3, 1.85, c3 - 0.6); head(s, h, x + 0.3, 2.2, c3 - 0.6);
  text(s, d, { x: x + 0.3, y: 2.75, w: c3 - 0.6, h: 0.8, fontSize: 15 });
  mono(s, ex, x + 0.3, 3.6, c3 - 0.6, 1.35, 14);
  text(s, why, { x: x + 0.3, y: 5.15, w: c3 - 0.6, h: 1.2, fontSize: 15, color: C.text1 });
});
text(s, "All three change spam only and keep it readable. Strengths were fixed before the final runs: 60% of the typical spam words, 10 chat words, 2 swaps.",
  { x: M, y: 6.75, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Mohammed Saeed", 70,
  "Attack one, disguise, built by Abdullah. It changes letters inside the typical spam words: FREE gets a " +
  "Cyrillic E, claim becomes c-l-4-i-m, text gets dots. A person reads the same word, but the filter has " +
  "never seen these new words, so it ignores them, and the spam evidence disappears.\n\n" +
  "Attack two, good words, built by Omar. It does the opposite: it adds ten everyday chat words at the end. " +
  "Each one pushes the score toward normal chat, and together they outvote the spam words.\n\n" +
  "Attack three, synonyms, built by Yahya. It swaps up to two words for synonyms and keeps whichever swap " +
  "lowers the spam score most. It never looks inside the filter; it only asks for the score, about 188 " +
  "times per message, like a real spammer testing messages.\n\n" +
  "All three only touch spam, keep it readable, and their strengths were fixed before our final " +
  "experiments. Now Kareem will show how we defend against them.",
  "HAND OVER to Kareem. If asked: the combined attack applies disguise, then synonyms, then good words.");

// ============================================================================================
// PART 2 · Kareem Atif: defenses and the live demo
const P2 = "2 · Defenses and demo (Kareem)";
pres.addSection({ title: P2 });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P2 });
s.addText("Undo the disguise, then train on attacks", { placeholder: "title" });
const c2 = (CW - 0.4) / 2;
[
  ["DEFENSE 1", "Normalizer", "Before the filter reads a message: look-alike letters back to Latin, dotted letters joined, number-for-letter swaps undone, but only when the result is a word seen in training.",
    "FRЕE → free · cl4im → claim", "Undoes almost all of the disguise attack, at zero cost on normal messages. Useless against good words and synonyms: they are real words."],
  ["DEFENSE 2", "Adversarial training", "Attack copies of the training spam with all three attacks, label them spam, and retrain. Test messages are never touched.",
    "train = train + attacked spam copies", "Fixes the good-words attack and most of the combined attack. Both defenses together work best."],
].forEach(([o, h, d, ex, res], i) => {
  const x = M + i * (c2 + 0.4);
  card(s, x, 1.6, c2, 4.95, `defense-${i}`);
  owner(s, o, x + 0.35, 1.85, c2 - 0.7); head(s, h, x + 0.35, 2.2, c2 - 0.7);
  text(s, d, { x: x + 0.35, y: 2.8, w: c2 - 0.7, h: 1.3, fontSize: 16 });
  mono(s, ex, x + 0.35, 4.2, c2 - 0.7, 0.7, 15);
  text(s, res, { x: x + 0.35, y: 5.15, w: c2 - 0.7, h: 1.1, fontSize: 16, bold: true, color: C.text1 });
});
notes(s, "Kareem Atif", 50,
  "Thank you, Mohammed. I worked on the defenses. The first one is a normalizer. Before the filter reads a " +
  "message, it turns look-alike letters back into normal letters, joins dotted letters and undoes " +
  "number-for-letter swaps, but only when the result is a word the filter saw in training, so normal SMS " +
  "slang like 2nite stays untouched. It undoes almost all of the disguise attack and costs nothing on " +
  "normal messages. But it cannot help against good words or synonyms, because those are real words.\n\n" +
  "So the second defense is adversarial training: we make attacked copies of the training spam with all " +
  "three attacks, label them spam, and retrain. The filter learns what attacked spam looks like. We never " +
  "touch the test messages, so there is no leakage. Together, the two defenses work best. Let me show you.",
  "If asked: the attack copies for synonyms are made against a model trained on clean data, with a different random seed from the test attacks.");

// Demo
s = pres.addSlide({ masterName: "ACCENT", sectionTitle: P2 });
s.addText("Live demo: watch it happen", { placeholder: "title" });
text(s, [
  { text: "Pick a spam message: the filter says SPAM.", options: { bullet: { type: "number" }, breakLine: true } },
  { text: "Apply all three attacks: the undefended filter says HAM, fooled.", options: { bullet: { type: "number" }, breakLine: true } },
  { text: "With both defenses on, the filter says SPAM again.", options: { bullet: { type: "number" }, breakLine: true } },
  { text: "Pick another message from the list: same story.", options: { bullet: { type: "number" } } },
], { x: M, y: 2.3, w: 11, h: 3.0, fontSize: 26, color: C.background1, paraSpaceAfter: 14 });
text(s, "Presented by Kareem Atif · streamlit run demo/app.py · backup: demo/demo.mp4",
  { x: M, y: 6.3, w: CW - 1.2, h: 0.4, fontSize: 16, color: C.background1 });
notes(s, "Kareem Atif", 70,
  "This app uses our real trained filters; every score is computed live. I pick the prize jackpot message, " +
  "Naive Bayes, and both defenses on. With no attack, frame one: the marker is far on the spam side of the " +
  "yellow line. Spam, caught. Now I apply all three attacks. The circled words are the changes. Frame two: " +
  "the marker slides across the line: ham, the filter is fooled. These blue bars are the added chat words " +
  "that pulled it over. Frame three is the defended filter: spam, caught again. And it is not one lucky " +
  "message: I pick the loan offer from the list, and it is the same story. Now my teammates will explain how " +
  "each filter works inside, starting with Omar and Naive Bayes.",
  "BEFORE THE TALK: open the app, click through Prize jackpot / Naive Bayes / Both once so the models are loaded. " +
  "The Message list has 6 real spam and 3 real chat messages from the test set; every spam one shows the full story on all three models. " +
  "If anything fails, play demo/demo.mp4 and move on. Never debug live. HAND OVER to Omar.");

// ============================================================================================
// PART 3 · The three models
const P3 = "3 · The three models (Omar, Yahya, Abdullah)";
pres.addSection({ title: P3 });
s = pres.addSlide({ masterName: "ACCENT", sectionTitle: P3 });
s.addText("Under the hood: three filters", { placeholder: "title" });
[["Naive Bayes", "Omar Hamdy", "Counts words; adds up how much more typical each is of spam."],
 ["Logistic Regression", "Yahya Kahilo", "Learns one weight per word; turns the sum into a probability."],
 ["Linear SVM", "Abdullah Zain", "Learns word weights that keep spam and chat as far apart as possible."]].forEach(([m, who, d], i) => {
  const x = M + i * (c3 + 0.3);
  text(s, m, { x, y: 2.6, w: c3, h: 0.6, fontSize: 28, bold: true, color: C.background1, fontFace: THEME.headFontFace });
  text(s, who, { x, y: 3.25, w: c3, h: 0.4, fontSize: 18, bold: true, color: C.accent5 });
  text(s, d, { x, y: 3.8, w: c3 - 0.2, h: 1.2, fontSize: 18, color: C.background1 });
});
text(s, "Same data, same preprocessing (lower-case, punctuation to spaces, English stop words removed), same attacks and defenses.",
  { x: M, y: 6.2, w: CW - 1.2, h: 0.65, fontSize: 16, color: C.background1 });
notes(s, "Omar Hamdy", 10,
  "We built three filters. They see the same data and face the same attacks and defenses, but each one " +
  "decides differently. I start with Naive Bayes, then Yahya with Logistic Regression and Abdullah with the SVM.",
  "ORDER: Omar about 75 seconds (2 slides), Yahya about 60 seconds (2 slides), Abdullah about 65 seconds (2 slides).");

// NB 1 (Omar)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P3 });
s.addText("Naive Bayes: add up the word evidence", { placeholder: "title" });
const steps = ["Message", "Clean", "Count words", "Naive Bayes", "SPAM / HAM"];
const sw = (CW - 4 * 0.25) / 5;
steps.forEach((t, i) => {
  const x = M + i * (sw + 0.25);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.55, w: sw, h: 0.6, rectRadius: 0.08,
    fill: { color: i === 3 ? C.accent1 : C.background1 }, line: { color: "DEDBD0", width: 1 }, objectName: `nb-step-${i}` });
  text(s, t, { x, y: 1.55, w: sw, h: 0.6, fontSize: 16, bold: true, align: "center", valign: "middle", color: i === 3 ? C.background1 : C.text1 });
});
card(s, M, 2.5, 6.6, 4.05, "nb-how");
owner(s, "OMAR HAMDY", M + 0.35, 2.75, 5.9);
text(s, [
  { text: "Clean: lower-case, punctuation to spaces, English stop words removed.", options: { bullet: true, breakLine: true } },
  { text: "Count: each message becomes word counts over 3,348 known words.", options: { bullet: true, breakLine: true } },
  { text: "Decide: start from the spam/chat ratio in training, then add, for every word, how much more typical it is of spam than of chat. Above 0 = spam.", options: { bullet: true, breakLine: true } },
  { text: "“Naive”: every word counts on its own; the order and context of words are ignored.", options: { bullet: true } },
], { x: M + 0.35, y: 3.15, w: 5.9, h: 3.2, fontSize: 16, paraSpaceAfter: 8 });
card(s, 7.6, 2.5, 5.133, 4.05, "nb-smoothing");
owner(s, "SMOOTHING (ALPHA = 0.1)", 7.95, 2.75, 4.5);
mono(s, "P(word | class) =\n (count + α) /\n (total + α × vocabulary)", 7.95, 3.15, 4.45, 1.35, 15);
text(s, "A word never seen in one class would get probability 0 and wipe out the whole score. Adding a small α keeps every word possible. Class priors are learned from training data (fit_prior = True).",
  { x: 7.95, y: 4.7, w: 4.45, h: 1.7, fontSize: 15 });
notes(s, "Omar Hamdy", 40,
  "I am Omar; I built the Naive Bayes filter and the good-words attack. A message goes through three steps. " +
  "First we clean it: lower-case, punctuation becomes spaces, and common English words are removed. Then we " +
  "count the words, over a vocabulary of 3,348 words. Then Naive Bayes decides: it starts from how common " +
  "spam is in training, and for every word adds how much more typical that word is of spam than of normal " +
  "chat. Above zero means spam. It is called naive because every word counts on its own; it ignores order " +
  "and context. One detail: a word never seen in one class would get probability zero and wipe out the whole " +
  "score, so we add a small smoothing value, alpha 0.1.");

// NB 2 (Omar)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P3 });
s.addText("Why good words beat Naive Bayes", { placeholder: "title" });
text(s, "ORIGINAL", { x: M, y: 1.65, w: colW, h: 0.3, fontSize: 13, bold: true, charSpacing: 1 });
text(s, "WITH TEN GOOD WORDS (ATTACK 2)", { x: M + colW + 0.5, y: 1.65, w: colW, h: 0.3, fontSize: 13, bold: true, charSpacing: 1 });
mono(s, "Congratulations! You won a free prize.", M, 2.0, colW, 1.2, 16);
mono(s, "Congratulations! You won a free prize. juz goin lor able early oh happy did dat class", M + colW + 0.5, 2.0, colW, 1.2, 16);
text(s, "Naive Bayes: SPAM (score +13.6)", { x: M, y: 3.35, w: colW, h: 0.45, fontSize: 20, bold: true, color: C.text1 });
text(s, "Naive Bayes: HAM (score −29.3)", { x: M + colW + 0.5, y: 3.35, w: colW, h: 0.45, fontSize: 20, bold: true, color: C.accent4 });
[["Every word votes", "Each chat word adds its own push toward chat. Ten of them outweigh prize and won."],
 ["No context", "Nothing checks whether the added words belong to the message."],
 ["0.379", "spam caught by Naive Bayes under good words alone, the lowest of all three filters (5 splits)."]].forEach(([h, b], i) => {
  const x = M + i * (c3 + 0.3);
  card(s, x, 4.15, c3, 2.4, `nb-why-${i}`);
  text(s, h, { x: x + 0.3, y: 4.35, w: c3 - 0.6, h: 0.6, fontSize: i === 2 ? 36 : 22, bold: true, color: i === 2 ? C.accent4 : C.text1, fontFace: THEME.headFontFace });
  text(s, b, { x: x + 0.3, y: 5.05, w: c3 - 0.6, h: 1.35, fontSize: 15 });
});
notes(s, "Omar Hamdy", 35,
  "This is why my attack hits Naive Bayes hardest. The message on the left scores plus 13.6: spam. Our attack " +
  "adds ten everyday chat words, and the score drops to minus 29: ham. Every word votes on its own, so ten " +
  "chat words outweigh prize and won, and nothing checks whether they belong to the message. Under this " +
  "attack alone, Naive Bayes catches only 38 percent of spam, the lowest of our three filters. Now Yahya, " +
  "with Logistic Regression.",
  "The attacked text is the real output of our attack on this message (seed 42).");

// LR 1 (Yahya)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P3 });
s.addText("Logistic Regression: one weight per word", { placeholder: "title" });
card(s, M, 1.6, 6.6, 4.95, "lr-how");
owner(s, "YAHYA KAHILO", M + 0.35, 1.85, 5.9);
head(s, "How it decides", M + 0.35, 2.2, 5.9);
mono(s, "z = b + Σ wᵢ · xᵢ      P(spam) = sigmoid(z)", M + 0.35, 2.75, 5.9, 0.7, 16);
text(s, [
  { text: "xᵢ is the TF-IDF score of word i: rare, telling words count more (words in fewer than 2 messages or over 95% of them are dropped).", options: { bullet: true, breakLine: true } },
  { text: "wᵢ is a learned weight: positive pushes toward spam, negative toward chat.", options: { bullet: true, breakLine: true } },
  { text: "The sigmoid turns the sum into a spam probability; z above 0 means P(spam) above 0.5.", options: { bullet: true, breakLine: true } },
  { text: "Training minimises log-loss with L2 regularisation; C sets how strong it is.", options: { bullet: true } },
], { x: M + 0.35, y: 3.65, w: 5.9, h: 2.8, fontSize: 15, paraSpaceAfter: 6 });
card(s, 7.6, 1.6, 5.133, 4.95, "lr-words");
owner(s, "STRONGEST WORDS (LEARNED WEIGHTS)", 7.95, 1.85, 4.5);
mono(s, "SPAM          CHAT\nuk     +8.13  lt     −3.93\ntxt    +7.39  gt     −3.90\nmobile +7.15  ll     −3.41\n150p   +6.74  ok     −3.10\nclaim  +6.53  later  −3.06", 7.95, 2.3, 4.45, 2.5, 15);
text(s, "The same kind of words as the SVM: it learns the same idea, with a different training rule.",
  { x: 7.95, y: 5.05, w: 4.45, h: 1.2, fontSize: 15 });
text(s, "Seed-42 training data. Source: results/top_features.csv.", { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 11 });
notes(s, "Yahya Kahilo", 30,
  "I am Yahya; I built Logistic Regression and the synonym attack. Each message becomes TF-IDF scores, so " +
  "rare, telling words count more. The model learns one weight per word, positive for spam and negative for " +
  "chat, adds them up, and the sigmoid turns the sum into a spam probability. Above 0.5 is spam. On the right " +
  "are its strongest words: uk, txt and mobile for spam; ok and later for chat.");

// LR 2 (Yahya)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P3 });
s.addText("Choosing its settings on training data only", { placeholder: "title" });
s.addTable([
  [hdr("C"), hdr("Class weight"), hdr("Spam caught"), hdr("F1")],
  [cell("1"), cell("none"), cell("0.729"), cell("0.838")],
  [cell("1"), cell("balanced"), cell("0.921"), cell("0.927")],
  [cell("10"), cell("balanced", { bold: true }), hit("0.923"), hit("0.939 ± 0.014")],
  [cell("100"), cell("balanced"), cell("0.925"), cell("0.943 ± 0.012")],
], { x: M, y: 1.6, w: 6.6, colW: [1.0, 1.9, 1.7, 2.0], rowH: 0.55, border: { type: "solid", pt: 0.75, color: "DEDBD0" },
  valign: "middle", margin: [0.06, 0.15, 0.06, 0.15] });
card(s, 7.6, 1.6, 5.133, 4.95, "lr-why");
owner(s, "WHY THESE SETTINGS", 7.95, 1.85, 4.5);
text(s, [
  { text: "Balanced weights: ", options: { bold: true, color: C.text1 } },
  { text: "only 13.4% of messages are spam, so each spam counts more in training. Spam caught rises from 0.729 to 0.921.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 8 } },
  { text: "C = 10: ", options: { bold: true, color: C.text1 } },
  { text: "within one standard deviation of C = 100, with stronger regularisation, so it is less likely to overfit." },
], { x: 7.95, y: 2.3, w: 4.45, h: 4.0, fontSize: 16 });
text(s, "5-fold stratified cross-validation on the training split (seed 42); the test set was never used. Source: results/decision_q2_cv.csv.",
  { x: M, y: 6.75, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Yahya Kahilo", 30,
  "We chose the settings with five-fold cross-validation on the training data only; the test set was never " +
  "used. Only 13.4 percent of messages are spam, so we used balanced class weights: each spam message counts " +
  "more in training, and spam caught rises from 73 to 92 percent. For C, 10 and 100 are within one standard " +
  "deviation, so we kept 10, the stronger regularisation, which is less likely to overfit. Now Abdullah, " +
  "with the SVM.");

// SVM 1
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P3 });
s.addText("Linear SVM: the widest gap between spam and chat", { placeholder: "title" });
card(s, M, 1.6, 6.6, 4.95, "svm-how");
owner(s, "ABDULLAH ZAIN", M + 0.35, 1.85, 5.9);
head(s, "How it decides", M + 0.35, 2.2, 5.9);
text(s, [
  { text: "TF-IDF turns a message into word scores: rare, telling words count more.", options: { bullet: true, breakLine: true } },
  { text: "The SVM learns one weight per word; score = start + Σ weight × word score; above 0 = spam.", options: { bullet: true, breakLine: true } },
  { text: "Training picks the weights that leave the widest gap (margin) between spam and chat.", options: { bullet: true, breakLine: true } },
  { text: "C = 1 balances a wide gap against training mistakes; C = 1 and C = 10 tie in 5-fold cross-validation on training data.", options: { bullet: true } },
], { x: M + 0.35, y: 2.8, w: 5.9, h: 3.5, fontSize: 16, paraSpaceAfter: 8 });
card(s, 7.6, 1.6, 5.133, 4.95, "svm-words");
owner(s, "STRONGEST WORDS (LEARNED WEIGHTS)", 7.95, 1.85, 4.5);
mono(s, "SPAM          CHAT\nuk     +2.20  liked  −1.12\nmobile +1.99  lt     −0.94\n150p   +1.75  gt     −0.76\ntxt    +1.73  home   −0.74\nclaim  +1.69", 7.95, 2.3, 4.45, 2.5, 15);
text(s, "lt and gt are leftovers of HTML codes (&lt; &gt;) in the chat messages of the dataset.",
  { x: 7.95, y: 5.05, w: 4.45, h: 1.2, fontSize: 15 });
text(s, "Seed-42 training data. Source: results/top_features.csv, results/decision_q2_cv.csv.", { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 11 });
notes(s, "Abdullah Zain", 35,
  "I am Abdullah; I built the linear SVM, the disguise attack and the app. Like Logistic Regression, the SVM " +
  "uses TF-IDF, so rare, telling words count more, and it learns one weight per word. The difference is how " +
  "it learns: it picks the weights that leave the widest possible gap, the margin, between spam and normal " +
  "chat. The setting C balances a wide gap against mistakes on the training data; C equal to 1 tied with 10 " +
  "in cross-validation, so we kept 1. On the right are its strongest words: uk, mobile and 150p mean spam; " +
  "liked and home mean chat.");

// SVM 2
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P3 });
s.addText("Accurate, but the margin is no shield", { placeholder: "title" });
const c4 = (CW - 0.9) / 4;
[["98.5%", "clean accuracy (seed 42)"], ["0.894", "spam caught, clean"], ["0.030", "spam caught, all three attacks"], ["0.835", "spam caught, both defenses"]].forEach(([n, l], i) => {
  const x = M + i * (c4 + 0.3);
  card(s, x, 1.6, c4, 2.3, `svm-stat-${i}`);
  text(s, n, { x: x + 0.3, y: 1.85, w: c4 - 0.6, h: 1.0, fontSize: 48, bold: true, color: i === 2 ? C.accent4 : (i === 3 ? C.accent1 : C.text1), fontFace: THEME.headFontFace });
  text(s, l, { x: x + 0.3, y: 2.95, w: c4 - 0.6, h: 0.8, fontSize: 16 });
});
text(s, [
  { text: "Why the margin does not help: ", options: { bold: true, color: C.text1 } },
  { text: "it protects against small noise. The attacks are not small: disguise removes the spam words, good words add many chat words. The score moves far, not a little." },
], { x: M, y: 4.3, w: CW, h: 1.0, fontSize: 18 });
text(s, [
  { text: "Most hurt by disguise: ", options: { bold: true, color: C.text1 } },
  { text: "0.812 spam caught under attack 1, the lowest of the three filters; the normalizer brings it back." },
], { x: M, y: 5.35, w: CW, h: 0.8, fontSize: 18 });
text(s, "Spam caught = recall, mean of 5 random splits unless marked. Source: results/summary_ci.csv.", { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 11 });
notes(s, "Abdullah Zain", 30,
  "The SVM is 98.5 percent accurate and catches about nine in ten spam messages. But under all three attacks " +
  "it catches only 3 percent. A wide margin protects against small noise, and these attacks are not small: " +
  "disguise removes the spam words and good words add many chat words, so the score moves far. It is also " +
  "the filter most hurt by disguise alone. With both defenses it catches 84 percent again. Mohammed will now " +
  "show the full evaluation.",
  "HAND OVER to Mohammed.");

// ============================================================================================
// PART 4 · Mohammed Saeed: evaluation and close
const P4 = "4 · Evaluation (Mohammed)";
pres.addSection({ title: P4 });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P4 });
s.addText("How we measured", { placeholder: "title" });
[
  ["Data", "5,574 SMS", "747 spam (13.4%). Stratified 80/20 split: 4,459 train, 1,115 test. Settings chosen on training data only."],
  ["The trap", "86.6% for free", "Always answering “ham” is already 86.6% accurate and catches no spam. So we judge by spam recall: the share of spam caught."],
  ["Not luck", "5 splits", "Everything repeated on 5 random splits with 95% confidence intervals, and McNemar tests on the same messages."],
].forEach(([o, h, b], i) => {
  const x = M + i * (c3 + 0.3);
  card(s, x, 1.6, c3, 2.65, `card-${i}`);
  owner(s, o.toUpperCase(), x + 0.3, 1.85, c3 - 0.6); head(s, h, x + 0.3, 2.2, c3 - 0.6);
  text(s, b, { x: x + 0.3, y: 2.75, w: c3 - 0.6, h: 1.4, fontSize: 15 });
});
[["98.6%", "Naive Bayes accuracy · recall 0.93"], ["97.9%", "Logistic Regression · recall 0.93"], ["98.5%", "Linear SVM · recall 0.90"]].forEach(([n, l], i) => {
  const x = M + i * (c3 + 0.3);
  text(s, n, { x, y: 4.6, w: c3, h: 1.0, fontSize: 60, bold: true, color: C.text1, fontFace: THEME.headFontFace });
  text(s, l, { x, y: 5.65, w: c3, h: 0.4, fontSize: 16 });
});
text(s, "Clean test set, seed-42 split. Sources: results/compendium_overall.csv, results/summary_ci.csv.", { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 11 });
notes(s, "Mohammed Saeed", 35,
  "Now the evaluation. On clean messages all three filters are about 98 percent accurate. But careful: 86.6 " +
  "percent of the messages are normal, so a filter that always says ham is already 86.6 percent accurate and " +
  "catches no spam at all. That is why we judge by spam recall, the share of spam caught: about nine in ten " +
  "for all three. And so the numbers are not luck, we repeated everything on five random splits and tested " +
  "the differences with McNemar's test.");

// Damage
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P4 });
s.addText("Spam caught collapses under the combined attack", { placeholder: "title" });
s.addTable([
  [hdr("Filter"), hdr("Clean"), hdr("Disguise"), hdr("Good words"), hdr("Synonyms"), hdr("All three")],
  [cell("Naive Bayes"), cell("0.929"), cell("0.914"), hit("0.379"), cell("0.824"), hit("0.090")],
  [cell("Logistic Regression"), cell("0.926"), cell("0.867"), cell("0.568"), cell("0.797"), hit("0.042")],
  [cell("Linear SVM"), cell("0.894"), cell("0.812"), cell("0.517"), cell("0.705"), hit("0.030")],
], { x: M, y: 1.6, w: CW, colW: [3.1, 1.6, 1.85, 1.95, 1.85, 1.783], rowH: 0.55, border: { type: "solid", pt: 0.75, color: "DEDBD0" },
  align: "left", valign: "middle", fontFace: "Calibri", margin: [0.06, 0.15, 0.06, 0.15] });
text(s, "From 9 in 10 to under 1 in 10", { x: M, y: 4.25, w: 6.5, h: 0.8, fontSize: 34, bold: true, color: C.accent4, fontFace: THEME.headFontFace });
text(s, "spam caught, clean vs all three attacks, no defense", { x: M, y: 5.05, w: 6.5, h: 0.4, fontSize: 16 });
text(s, [{ text: "Good words hurt Naive Bayes most ", options: { bold: true, color: C.text1 } },
  { text: "(0.379): it adds up evidence word by word, so enough chat words outvote the spam words." }],
  { x: 7.6, y: 4.3, w: CW - 7.0, h: 1.3, fontSize: 17 });
text(s, "Spam recall, mean of 5 random splits (seeds 42, 1, 2, 3, 4). Bold orange = worst cells. Source: results/summary_ci.csv.",
  { x: M, y: 6.95, w: 11, h: 0.3, fontSize: 11 });
notes(s, "Mohammed Saeed", 35,
  "Here is the damage, averaged over five splits. Each attack alone hurts; good words are the strongest " +
  "single attack, and Naive Bayes falls to 38 percent, as Omar explained. But look at the last column: with " +
  "all three attacks, Naive Bayes catches 9 percent, Logistic Regression 4 percent and the SVM 3 percent. " +
  "From nine in ten to under one in ten.",
  "If asked: the attack success rate is 90 to 97 percent; under the combined attack NB's ROC-AUC drops to 0.305 (seed 42), worse than chance.");

// Recovery
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P4 });
s.addText("Both defenses win back most of the spam", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Clean, no defense", labels: ["Naive Bayes", "Logistic Regression", "Linear SVM"], values: [0.929, 0.926, 0.894] },
  { name: "All three attacks, no defense", labels: ["Naive Bayes", "Logistic Regression", "Linear SVM"], values: [0.090, 0.042, 0.030] },
  { name: "All three attacks, both defenses", labels: ["Naive Bayes", "Logistic Regression", "Linear SVM"], values: [0.809, 0.838, 0.835] },
], { x: M, y: 1.45, w: CW, h: 5.1, barDir: "bar", barGrouping: "clustered", barGapWidthPct: 60,
  chartColors: [HEX.accent3, HEX.accent2, HEX.accent1], catAxisOrientation: "maxMin",
  valAxisMinVal: 0, valAxisMaxVal: 1, valAxisLabelFormatCode: "0%", dataLabelFormatCode: "0.000",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 13, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 16, catAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontSize: 12, valAxisLabelColor: HEX.dk2, valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: "DEDBD0", size: 0.5 }, catGridLine: { style: "none" },
  showLegend: true, legendPos: "t", legendFontSize: 14, legendColor: HEX.dk2, legendFontFace: "+mn-lt",
  showTitle: false, objectName: "recovery-chart" });
text(s, "Spam recall, mean of 5 random splits. Not luck: McNemar tests are significant in 5 of 5 splits for every filter (Holm-corrected).",
  { x: M, y: 6.75, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Mohammed Saeed", 25,
  "With both of Kareem's defenses, under the full combined attack, the filters catch 81, 84 and 83 percent " +
  "of spam again. This is significant in all five splits for every filter. Logistic Regression and the SVM " +
  "lose nothing on clean messages.",
  "Grey = clean, orange = attacked, blue = attacked but defended. 95% confidence intervals are in results/summary_ci.csv.");

// Limits
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: P4 });
s.addText("Two honest limits", { placeholder: "title" });
[
  ["NEW ATTACKS ARE NOT COVERED", "0.611 → 0.450", "Logistic Regression’s spam caught under good words when adversarial training saw only the other two attacks (seed 42). It got worse. Adversarial training protects against attacks it has seen, not new ones."],
  ["A SMALL PRICE FOR NAIVE BAYES", "−1.5 points", "Naive Bayes’ clean accuracy with both defenses (± 0.4 over 5 splits). Inside our 2-point budget, but real (McNemar, Holm p = 0.025): spam copies full of chat words teach it that those words also mean spam."],
].forEach(([o, n, b], i) => {
  const x = M + i * (c2 + 0.4);
  card(s, x, 1.6, c2, 4.4, `limit-${i}`);
  owner(s, o, x + 0.35, 1.85, c2 - 0.7);
  text(s, n, { x: x + 0.35, y: 2.25, w: c2 - 0.7, h: 1.1, fontSize: 54, bold: true, color: C.accent4, fontFace: THEME.headFontFace });
  text(s, b, { x: x + 0.35, y: 3.55, w: c2 - 0.7, h: 2.2, fontSize: 16 });
});
text(s, "Logistic Regression and the linear SVM pay no clean cost. Sources: results/loao_seed42.csv, results/clean_cost_ci.csv, results/mcnemar_summary.csv.",
  { x: M, y: 6.6, w: CW - 1.2, h: 0.5, fontSize: 12 });
notes(s, "Mohammed Saeed", 30,
  "Two honest limits. First, adversarial training only protects against attacks it has seen. When we trained " +
  "it without the good-words attack, Logistic Regression caught 45 percent of good-words spam instead of 61: " +
  "worse than no defense. Second, Naive Bayes pays a small price: about 1.5 points less accuracy on normal " +
  "messages. Inside our 2-point budget, but real.",
  "Say this plainly: it is the slide that makes the work credible. Naive Bayes with good words held out shows the same pattern (0.443 → 0.456).");

// Takeaways
s = pres.addSlide({ masterName: "DARK", sectionTitle: P4 });
s.addText("Takeaways", { placeholder: "title", y: 0.7, h: 0.9, fontSize: 40 });
[
  "Word-counting spam filters are about 98% accurate and still easy to fool with readable edits.",
  "Normalization plus adversarial training recovers most of the loss: spam caught 0.03–0.09 back to 0.81–0.84.",
  "That protection covers only the attacks we trained on. “Evasion-proof” is a question, not a promise.",
].forEach((t, i) => {
  const y = 1.95 + i * 1.25;
  text(s, String(i + 1), { x: M, y, w: 0.8, h: 0.9, fontSize: 44, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
  text(s, t, { x: M + 1.0, y: y + 0.08, w: CW - 1.0, h: 1.0, fontSize: 24, color: C.background1 });
});
text(s, "Questions? Each of us answers for our own part.  ·  github.com/ZGxED/Spam-Evasion",
  { x: M, y: 6.3, w: CW, h: 0.45, fontSize: 18, color: C.accent5 });
notes(s, "Mohammed Saeed", 20,
  "To sum up: word-counting spam filters are about 98 percent accurate and still easy to fool with readable " +
  "edits. Normalization plus adversarial training wins most of it back. But that protection covers only the " +
  "attacks we trained on, so evasion-proof is a question, not a promise. Thank you. Each of us can answer " +
  "questions about our own part.",
  "Q&A routing: Naive Bayes, good words → Omar. Logistic Regression, synonyms → Yahya. SVM, disguise, the app → Abdullah. " +
  "Defenses → Kareem. Data, statistics, limits → Mohammed. Answer in two sentences, then stop. Never guess a number.");

// ============================================================================================
// Backup slides (show only when a question needs them)
pres.addSection({ title: "Backup for questions" });

// B1. Naive Bayes baseline tables
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Backup for questions" });
s.addText("Backup: Naive Bayes, full baseline evaluation", { placeholder: "title" });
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
text(s, "Seed-42 test set (1,115 messages). Sources: results/compendium_nb_*.csv, results/top_features.csv, results/nb_attributes.csv.",
  { x: M, y: 6.95, w: 11, h: 0.3, fontSize: 11 });
notes(s, "Omar Hamdy (only if asked)", 30,
  "Show this if asked for the baseline tables. Naive Bayes misses 10 of 149 spam messages and " +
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
