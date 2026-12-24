"use strict";
/* Kisan-Sathi web UI. Server data only reaches the page through textContent and attributes. */

const LANGS = ["en", "hi", "hinglish"];

// Every UI string, as [English, Hindi, Hinglish].
const STRINGS = {
  appName: ["Kisan-Sathi", "किसान साथी", "Kisan-Sathi"],
  skip: ["Skip to content", "मुख्य भाग पर जाएँ", "Main content par jayein"],
  demoBadge: ["Demo mode: no AI model", "डेमो मोड: AI मॉडल नहीं है",
    "Demo mode: AI model nahi hai"],
  notReady: ["The AI model is not ready. Questions may fail.",
    "AI मॉडल तैयार नहीं है। सवाल का जवाब मिलने में दिक्कत हो सकती है।",
    "AI model ready nahi hai. Jawab milne mein dikkat ho sakti hai."],
  heroTitle: ["Ask the way you speak.", "जैसे बोलते हैं, वैसे पूछें।", "Jaise bolte hain, waise poochhein."],
  about: ["About this project and its limits", "इस प्रोजेक्ट और इसकी सीमाओं के बारे में", "Is project aur iski seemaon ke baare mein"],
  askNote: ["Public demo: please do not enter personal details.",
    "सार्वजनिक डेमो: निजी जानकारी न लिखें।", "Public demo: niji jaankari na likhein."],
  publicNote: ["Public demo on a small free server. Your ledger and calendar are kept apart from other visitors and deleted after a day without use. Please do not enter personal details.",
    "यह छोटे मुफ़्त सर्वर पर सार्वजनिक डेमो है। आपका बहीखाता और कैलेंडर दूसरों से अलग रहता है और एक दिन इस्तेमाल न होने पर मिट जाता है। निजी जानकारी न लिखें।",
    "Yeh chhote free server par public demo hai. Aapka ledger aur calendar doosron se alag rehta hai aur ek din istemal na hone par mit jaata hai. Niji jaankari na likhein."],
  step_safety: ["Checking that nobody is in danger…", "देखा जा रहा है कि कोई खतरे में तो नहीं…", "Dekh rahe hain ki koi khatre mein to nahi…"],
  step_search: ["Finding the right guide…", "सही गाइड खोजी जा रही है…", "Sahi guide dhoond rahe hain…"],
  step_write: ["Reading the guide and writing the answer. You can open the guide below now.",
    "गाइड पढ़कर जवाब लिखा जा रहा है। नीचे गाइड अभी खोल सकते हैं।",
    "Guide padhkar jawab likh rahe hain. Neeche guide abhi khol sakte hain."],
  err_busy: ["Several people are asking right now. Please try again in a minute.",
    "अभी कई लोग पूछ रहे हैं। एक मिनट बाद फिर कोशिश करें।",
    "Abhi kai log poochh rahe hain. Ek minute baad phir koshish karein."],
  navLabel: ["Sections", "भाग", "Sections"],
  tabAsk: ["Ask", "पूछें", "Poochhein"],
  tabLedger: ["Ledger", "बहीखाता", "Bahi-khata"],
  tabFarm: ["My farm", "मेरा खेत", "Mera khet"],
  tabContacts: ["Contacts", "संपर्क", "Contacts"],
  settings: ["Settings", "सेटिंग्स", "Settings"],
  language: ["Language", "भाषा", "Bhasha"],
  crop: ["Crop", "फसल", "Fasal"],
  cancel: ["Cancel", "रद्द करें", "Cancel karein"],
  close: ["Close", "बंद करें", "Band karein"],
  save: ["Save", "सहेजें", "Save karein"],
  del: ["Delete", "हटाएँ", "Hatayein"],
  choose: ["Choose", "चुनें", "Chunein"],

  askTitle: ["Ask Sathi", "साथी से पूछें", "Sathi se poochhein"],
  welcome: ["Ask about wheat or potato farming. You can type or speak.",
    "नमस्ते! गेहूं या आलू की खेती के बारे में पूछें। आप लिखकर या बोलकर पूछ सकते हैं।",
    "Namaste! Gehun ya aloo ki kheti ke baare mein poochhein. Likh kar ya bol kar poochh sakte hain."],
  questionLabel: ["Your question", "आपका सवाल", "Aapka sawaal"],
  questionPh: ["Type your question…", "अपना सवाल लिखें…", "Apna sawaal likhein…"],
  presetsLabel: ["Quick questions", "त्वरित प्रश्न", "Quick questions"],
  send: ["Send", "पूछें", "Poochhein"],
  speak: ["Speak", "बोलें", "Bolein"],
  stopRec: ["Stop", "रोकें", "Rokein"],
  recording: ["Recording… {n} s", "रिकॉर्डिंग चल रही है… {n} सेकंड",
    "Recording chal rahi hai… {n} sec"],
  preparing: ["Preparing audio…", "आवाज़ तैयार हो रही है…", "Audio taiyaar ho raha hai…"],
  micDenied: [
    "Microphone permission was denied. Allow it in your browser settings, or type your question.",
    "माइक्रोफ़ोन की अनुमति नहीं मिली। ब्राउज़र सेटिंग में अनुमति दें, या सवाल लिखें।",
    "Microphone ki permission nahi mili. Browser settings mein allow karein, ya sawaal likhein."],
  micUnavailable: ["Voice recording is not available here. Please type your question.",
    "यहाँ आवाज़ रिकॉर्ड नहीं हो सकती। कृपया सवाल लिखें।",
    "Yahan voice record nahi ho sakti. Kripya sawaal likhein."],
  micFailed: ["The recording could not be processed. Please try again.",
    "रिकॉर्डिंग तैयार नहीं हो सकी। फिर से कोशिश करें।",
    "Recording process nahi ho saki. Dobara koshish karein."],
  checkVoice: ["Check what was heard, correct it, then press Send. Hindi is often misheard.",
    "जो सुना गया उसे जाँचें, ठीक करें, फिर भेजें। हिन्दी अक्सर गलत सुनी जाती है।",
    "Jo suna gaya use jaanchein, theek karein, phir bhejein. Hindi aksar galat suni jaati hai."],
  you: ["You asked", "आपका सवाल", "Aapka sawaal"],
  thinking: ["Looking for an answer…", "जवाब खोजा जा रहा है…", "Jawab dhoonda ja raha hai…"],
  answerReady: ["Answer ready.", "जवाब तैयार है।", "Jawab taiyaar hai."],
  fullGuide: ["Read the full guide text", "पूरी गाइड पढ़ें", "Poori guide padhein"],
  caution: ["The answer is a summary and can leave something out. Before using any chemical, read the full guide and the label.",
    "जवाब एक सारांश है, इसमें कुछ छूट सकता है। कोई भी दवा डालने से पहले पूरी गाइड और लेबल पढ़ें।",
    "Jawab ek saaransh hai, isme kuch chhoot sakta hai. Koi bhi dawa daalne se pehle poori guide aur label padhein."],
  sources: ["Guides used", "इस्तेमाल की गई गाइड", "Istemal ki gayi guides"],
  abstainTitle: ["No guide found for this", "इसके लिए कोई गाइड नहीं मिली",
    "Iske liye koi guide nahi mili"],
  safetyTitle: ["Get help now", "तुरंत मदद लें", "Turant madad lein"],
  call: ["Call", "कॉल करें", "Call karein"],

  err_model_unavailable: ["The AI model is not available.", "AI मॉडल उपलब्ध नहीं है।",
    "AI model available nahi hai."],
  err_asr_unavailable: ["Voice recognition is not available. Please type your question.",
    "आवाज़ पहचान उपलब्ध नहीं है। कृपया सवाल लिखें।",
    "Voice recognition available nahi hai. Sawaal likh kar poochhein."],
  err_asr_empty: ["No speech was heard. Please record again.",
    "कोई आवाज़ समझ नहीं आई। फिर से रिकॉर्ड करें।",
      "Koi awaaz samajh nahi aayi. Dobara record karein."],
  err_internal: ["The answer failed because of an app error.", "ऐप की गड़बड़ी से जवाब नहीं बन सका।",
    "App error ki wajah se jawab nahi ban saka."],
  err_network: ["Could not reach the app server.", "ऐप सर्वर से संपर्क नहीं हो सका।",
    "App server se connect nahi ho saka."],
  err_cut: ["The answer was cut off before it finished. Do not rely on it.",
    "जवाब पूरा होने से पहले रुक गया। इस पर भरोसा न करें।",
    "Jawab poora hone se pehle ruk gaya. Is par bharosa na karein."],
  failLoad: ["Could not load this.", "यह लोड नहीं हो सका।", "Yeh load nahi ho saka."],
  failSave: ["Could not save.", "सहेजा नहीं जा सका।", "Save nahi ho saka."],
  failDelete: ["Could not delete.", "हटाया नहीं जा सका।", "Delete nahi ho saka."],
  failParse: ["Could not read the details.", "विवरण नहीं निकाला जा सका।",
    "Details nahi nikal saki."],

  ledgerTitle: ["Digital ledger", "डिजिटल बहीखाता", "Digital bahi-khata"],
  income: ["Income", "कुल आय", "Kul income"],
  expense: ["Expense", "कुल व्यय", "Kul kharcha"],
  balance: ["Balance", "बचत", "Bachat"],
  ledgerTextLabel: ["Write the transaction", "लेनदेन लिखें", "Transaction likhein"],
  ledgerTextPh: ["e.g. sold 40 kg wheat for 1200 rupees today",
    "उदा. मैंने आज 1200 रुपये में 40 किलो गेहूं बेचा", "e.g. aaj 1200 Rs mein 40 kg gehun becha"],
  parse: ["Read details", "विवरण निकालें", "Details nikalein"],
  parsing: ["Reading…", "पढ़ा जा रहा है…", "Padh rahe hain…"],
  verifyTitle: ["Check before saving", "सहेजने से पहले जाँचें", "Save karne se pehle check karein"],
  warn_item_missing: ["Item not found. Please add it.", "चीज़ का नाम नहीं मिला। कृपया लिखें।",
    "Cheez ka naam nahi mila. Kripya likhein."],
  warn_amount_missing: ["Amount not found. Please add it.", "रकम नहीं मिली। कृपया लिखें।",
    "Rakam nahi mili. Kripya likhein."],
  warn_amount_unclear: ["Is that the price for one unit or for everything? Please write the total amount.",
    "यह एक इकाई का भाव है या कुल रकम? कृपया कुल रकम लिखें।",
    "Yeh ek unit ka bhav hai ya kul rakam? Kripya kul rakam likhein."],
  warn_type_missing: ["Sale or purchase? Please choose.", "बिक्री या खरीद? कृपया चुनें।",
    "Bikri ya kharid? Kripya chunein."],
  method_llm: ["Read by the AI model", "AI मॉडल ने पढ़ा", "AI model ne padha"],
  method_rules: ["Read by simple rules (no AI)", "साधारण नियमों से पढ़ा (AI नहीं)",
    "Simple rules se padha (AI nahi)"],
  date: ["Date", "तारीख", "Tareekh"],
  type: ["Type", "प्रकार", "Type"],
  sale: ["Sale", "बिक्री", "Bikri"],
  purchase: ["Purchase", "खरीद", "Khareed"],
  item: ["Item", "सामग्री", "Item"],
  quantity: ["Quantity", "मात्रा", "Quantity"],
  unit: ["Unit", "इकाई", "Unit"],
  amount: ["Amount (₹)", "रकम (₹)", "Rakam (₹)"],
  saved: ["Saved to the ledger.", "बहीखाता में जुड़ गया।", "Ledger mein save ho gaya."],
  entriesTitle: ["All transactions", "सभी लेनदेन", "Sabhi transactions"],
  exportCsv: ["Export CSV", "CSV निकालें", "CSV nikalein"],
  sampleNote: ["The entries marked Sample are made up, to show how the ledger looks.",
    "“नमूना” लिखी प्रविष्टियाँ काल्पनिक हैं, सिर्फ़ यह दिखाने के लिए कि बहीखाता कैसा दिखता है।",
    "Jin par Sample likha hai woh kaalpanik hain, sirf yeh dikhane ke liye ki ledger kaisa dikhta hai."],
  clearSamples: ["Remove samples", "नमूने हटाएँ", "Samples hatayein"],
  sample: ["Sample", "नमूना", "Sample"],
  calSource: ["Dates are counted from your sowing date, using:", "तारीखें आपकी बुवाई की तारीख से गिनी गई हैं। आधार:", "Tareekhein aapki buwai ki tareekh se gini gayi hain. Aadhaar:"],
  calLimit: ["They do not know your weather or variety. Harvest dates are approximate.", "इनमें आपका मौसम या किस्म शामिल नहीं है। कटाई/खुदाई की तारीखें अनुमानित हैं।", "Inmein aapka mausam ya kism shaamil nahi hai. Katai/khudai ki tareekhein anumaanit hain."],
  noEntries: ["No transactions yet.", "अभी कोई लेनदेन नहीं है।", "Abhi koi transaction nahi hai."],
  confirmEntry: ["Delete this transaction?", "क्या यह लेनदेन हटाना है?",
    "Yeh transaction delete karein?"],

  calendarTitle: ["Crop calendar", "फसल कैलेंडर", "Crop calendar"],
  addCalendar: ["Add a field", "खेत जोड़ें", "Khet jodein"],
  allTasks: ["Full calendar", "पूरा कैलेंडर", "Poora calendar"],
  variety: ["Variety", "किस्म", "Variety"],
  varietyPh: ["e.g. HD-2967", "उदा. HD-2967", "e.g. HD-2967"],
  sowDate: ["Sowing date", "बुवाई की तारीख", "Buwai ki tareekh"],
  changeDate: ["Change date", "तारीख बदलें", "Date badlein"],
  createCalendar: ["Add field", "खेत जोड़ें", "Khet jodein"],
  noCalendars: ["No field added yet.", "अभी कोई खेत नहीं जुड़ा।", "Abhi koi khet nahi juda."],
  confirmCalendar: ["Delete this calendar?", "क्या यह कैलेंडर हटाना है?",
    "Yeh calendar delete karein?"],
  skipTask: ["Skip", "छोड़ें", "Skip karein"],
  unskipTask: ["Undo skip", "वापस लाएँ", "Wapas layein"],
  skipped: ["Skipped", "छोड़ा गया", "Skip kiya"],
  nudge_today: ["Today", "आज", "Aaj"],
  nudge_upcoming: ["In {n} days", "{n} दिन में", "{n} din mein"],
  nudge_overdue: ["{n} days overdue", "{n} दिन देर", "{n} din late"],
  openCalendar: ["Open My farm", "'मेरा खेत' खोलें", "'Mera khet' kholein"],

  contactsTitle: ["Helplines and officers", "हेल्पलाइन और कृषि अधिकारी",
    "Helpline aur krishi officers"],
  contactsDesc: ["In an emergency or pesticide poisoning, call at once.",
    "आपातकाल या कीटनाशक ज़हर की स्थिति में तुरंत फ़ोन करें।",
    "Emergency ya pesticide poisoning mein turant phone karein."],
  kind_emergency: ["Emergency", "आपातकाल", "Emergency"],
  kind_poison: ["Poison help", "ज़हर से जुड़ी मदद", "Poison helpline"],
  kind_mental_health: ["Emotional support", "मानसिक सहारा", "Mansik sahara"],
  kind_agriculture: ["Farming help", "खेती की मदद", "Kheti ki madad"],
  scope_national: ["All India", "पूरे भारत में", "Poore India mein"],
  scope_up: ["Uttar Pradesh", "उत्तर प्रदेश", "Uttar Pradesh"],
  scope_kanpur_dehat: ["Kanpur Dehat", "कानपुर देहात", "Kanpur Dehat"],
  sourceLink: ["Source", "स्रोत", "Source"],
  verified: ["checked {d}", "{d} को जाँचा", "{d} ko check kiya"],

  onboardTitle: ["Welcome to Kisan-Sathi", "किसान साथी में आपका स्वागत है",
    "Kisan-Sathi mein swagat hai"],
  onboardIntro: ["Your details stay on this device.", "आपकी जानकारी इसी डिवाइस पर रहती है।",
    "Aapki jaankari isi device par rehti hai."],
  yourName: ["Your name", "आपका नाम", "Aapka naam"],
  district: ["District", "ज़िला", "Zila"],
  state: ["State", "राज्य", "Rajya"],
  resetDesc: ["This deletes your profile, crop calendars and ledger.",
    "इससे आपकी प्रोफ़ाइल, फसल कैलेंडर और बहीखाता मिट जाएँगे।",
    "Isse aapka profile, calendar aur ledger delete ho jayega."],
  reset: ["Delete all data", "सारा डेटा मिटाएँ", "Saara data delete karein"],
  confirmReset: ["Delete everything? This cannot be undone.",
    "सब कुछ मिटाएँ? इसे वापस नहीं लाया जा सकता।",
    "Sab kuch delete karein? Yeh wapas nahi aayega."],
};

const PRESETS = {
  wheat: [
    ["Wheat leaves are turning yellow, what should I do?", "गेहूं में पीलापन आ रहा है, क्या करूँ?",
      "Gehun mein peelapan aa raha hai, kya karein?"],
    ["When is my next watering?", "मेरी अगली सिंचाई कब है?", "Meri agli sinchai kab hai?"],
    ["When should I irrigate wheat?", "गेहूं की सिंचाई की CRI अवस्था कब आती है?",
      "Gehun ki CRI sinchai stage kab aati hai?"],
    ["What fertilizer dose does wheat need?", "गेहूं के लिए खाद की सही मात्रा क्या है?",
      "Gehun ke liye khaad ki sahi matra kya hai?"],
  ],
  potato: [
    ["How do I protect potatoes from late blight?", "आलू में पछेती झुलसा रोग से कैसे बचाएँ?",
      "Aloo ko late blight se kaise bachayein?"],
    ["When should potatoes be earthed up?", "आलू पर मिट्टी कब और कैसे चढ़ानी चाहिए?",
      "Aloo par mitti kab aur kaise chadhayein?"],
    ["What spacing should I use for planting potatoes?",
      "आलू बोने की दूरी और गहराई कितनी होनी चाहिए?",
      "Aloo lagane ki doori aur gehraai kitni honi chahiye?"],
  ],
};

const MAX_RECORD_SECONDS = 30;
const state = {
  lang: "hi", profile: null, health: null, crops: [], history: [], busy: false, parsing: false,
  saving: false, abort: null, parsed: null,
};

const $ = (sel) => document.querySelector(sel);

/** Browser storage can be blocked, for example in a private window or an embedded page. */
const store = {
  get(key) { try { return localStorage.getItem(key); } catch { return null; } },
  set(key, value) { try { localStorage.setItem(key, value); } catch { /* kept for this page only */ } },
};

/** A random ID keeps visitors of a public demo apart. It says nothing about the person. */
const VISITOR = store.get("visitor")
  || Array.from(crypto.getRandomValues(new Uint8Array(18)), (b) => b.toString(16).padStart(2, "0")).join("");
store.set("visitor", VISITOR);

/** fetch with the visitor ID, which every request needs on a public demo. */
const send = (path, options = {}) =>
  fetch(path, { ...options, headers: { ...options.headers, "X-Visitor": VISITOR } });

/** Look up a UI string in the current language; {n} style fields come from vars. */
function t(key, vars = {}) {
  const row = STRINGS[key];
  const text = row ? row[LANGS.indexOf(state.lang)] : key;
  return text.replace(/\{(\w+)\}/g, (_, name) => vars[name]);
}

/** Pick the current language from a server {en, hi, hinglish?} object. */
function pick(obj) {
  if (!obj || typeof obj === "string") return obj || "";
  return obj[state.lang] || obj.en || obj.hi || "";
}

/** Create an element. Strings and numbers become text nodes, never markup. */
function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (value !== false && value !== null && value !== undefined) node.setAttribute(key, value);
  }
  node.append(...children.filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}

/** Only http(s) links from data are made clickable. */
function link(url, text) {
  if (!/^https?:\/\//i.test(url || "")) return el("span", {}, text);
  return el("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, text);
}

function showError(node, prefix, error) {
  const detail = error ? ` (${error.message})` : "";
  node.textContent = `${prefix}${detail}`;
  node.hidden = false;
}

/** fetch wrapper that turns network and API errors into thrown Errors. */
async function api(path, options = {}) {
  if (options.json !== undefined) {
    options = { ...options, headers: { "Content-Type": "application/json" },
      body: JSON.stringify(options.json) };
  }
  let res;
  try {
    res = await send(path, options);
  } catch {
    throw new Error(t("err_network"));
  }
  if (!res.ok) {
    const data = await res.json().catch(() => null);
    throw new Error(data?.error?.message || `HTTP ${res.status}`);
  }
  return res.status === 204 ? null : res.json();
}

function today() {
  const d = new Date();
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}

function fmtDate(iso) {
  const d = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(d.getTime())) return iso || "";
  const locale = state.lang === "hi" ? "hi-IN" : "en-IN";
  return d.toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" });
}

function money(n) {
  if (typeof n !== "number") return "-";
  return n.toLocaleString("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 });
}

/* ---------- Markdown: paragraphs, bold, bullet and numbered lists, built as nodes ---------- */

function inline(node, text) {
  text.split(/\*\*(.+?)\*\*/g).forEach((part, i) => {
    if (part) node.append(i % 2 ? el("strong", {}, part) : part);
  });
  return node;
}

function renderMarkdown(target, text) {
  const nodes = [];
  let list = null;
  for (const raw of text.split("\n")) {
    const line = raw.trim();
    const bullet = line.match(/^[-*•]\s+(.*)/);
    const numbered = line.match(/^(\d+)[.)]\s+(.*)/);
    if (bullet || numbered) {
      const tag = bullet ? "UL" : "OL";
      if (!list || list.tagName !== tag) {
        list = el(tag.toLowerCase(), numbered ? { start: numbered[1] } : {});
        nodes.push(list);
      }
      list.append(inline(el("li"), bullet ? bullet[1] : numbered[2]));
    } else {
      list = null;
      const heading = line.match(/^#{1,6}\s+(.*)/);
      if (heading) nodes.push(el("p", {}, el("strong", {}, heading[1])));
      else if (line) nodes.push(inline(el("p"), line));
    }
  }
  target.replaceChildren(...nodes);
}

/* ---------- Contacts ---------- */

const dial = (c) => String(c.phone || "").replace(/[^\d+*#]/g, "");
const callButton = (c) => el("a", { class: "btn primary call", href: `tel:${dial(c)}`,
  "aria-label": `${t("call")} ${pick(c.name)}: ${c.phone}` }, `${t("call")} ${c.phone}`);

function contactItem(c) {
  const name = pick(c.name);
  const number = dial(c);
  const meta = [c.hours, STRINGS[`scope_${c.scope}`] ? t(`scope_${c.scope}`) : c.scope]
    .filter(Boolean).join(" · ");
  return el("li", { class: "contact" },
    el("h3", {}, name),
    el("p", {}, pick(c.purpose)),
    el("p", { class: "muted" }, meta),
    c.source_url ? el("p", { class: "muted" }, link(c.source_url, t("sourceLink")),
      c.verified ? ` · ${t("verified", { d: fmtDate(c.verified) })}` : "") : null,
    number ? callButton(c) : null);
}

const contactList = (contacts) => el("ul", { class: "list" }, ...contacts.map(contactItem));

async function loadContacts() {
  const box = $("#contacts");
  try {
    const contacts = await api("/api/contacts");
    const kinds = ["emergency", "poison", "mental_health", "agriculture"];
    box.replaceChildren(...kinds.flatMap((kind) => {
      const group = contacts.filter((c) => c.kind === kind);
      return group.length ? [el("h2", {}, t(`kind_${kind}`)), contactList(group)] : [];
    }));
  } catch (error) {
    box.replaceChildren(el("p", { class: "notice error", role: "alert" },
      `${t("failLoad")} (${error.message})`));
  }
}

/* ---------- Ask ---------- */

/** Parse an NDJSON response body, holding back any line split across chunks. */
async function readEvents(body, onEvent) {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    buffer += done ? decoder.decode() : decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = done ? "" : lines.pop();
    lines.filter((line) => line.trim()).forEach((line) => onEvent(JSON.parse(line)));
    if (done) return;
  }
}

/** Build the two bubbles for one question and return a handler for stream events. */
function newTurn(message) {
  const userText = el("div", { class: "bubble user" }, message);
  const status = el("p", { class: "muted" }, t("thinking"));
  const answer = el("div", { class: "answer", "aria-live": "polite", "aria-busy": "true" });
  const bot = el("article", { class: "bubble bot" }, status, answer);
  document.body.classList.remove("urgent");
  document.body.classList.add("chatting");
  $("#chat").append(el("h2", { class: "sr-only" }, t("you")), userText, bot);
  setScene();
  // Keep the question at the top while the answer grows, until the reader scrolls.
  const box = $("#scroll");
  let pinned = null;
  const pin = () => {
    if (pinned !== null && Math.abs(box.scrollTop - pinned) > 4) return;
    box.scrollTop += userText.getBoundingClientRect().top - box.getBoundingClientRect().top - 12;
    pinned = box.scrollTop;
  };
  pin();
  const turn = { question: message, answer: "", ended: false, ok: true };
  let sources = null;

  turn.fail = (text) => {
    turn.ok = false;
    bot.append(el("p", { class: "notice error", role: "alert" }, text));
  };
  turn.finish = () => {
    answer.setAttribute("aria-busy", "false");
    status.remove();
    pin();
  };
  turn.handle = (ev) => {
    if (ev.type === "status") {
      status.textContent = t(`step_${ev.step}`);
    } else if (ev.type === "safety") {
      turn.ok = false;
      status.remove();
      bot.className = "bubble safety";
      document.body.classList.add("urgent");
      bot.setAttribute("role", "alert");
      answer.textContent = ev.text;
      // The first numbers come before the text, so they can be tapped without scrolling.
      bot.prepend(el("h2", {}, t("safetyTitle")), el("div", { class: "call-now" },
        ...(ev.contacts || []).filter(dial).slice(0, 2).map(callButton)));
      bot.append(contactList(ev.contacts || []),
        // Calling stays first. The message is only prepared, never sent from here.
        shareButton(ev.category === "self_harm" ? "" : message, true));
    } else if (ev.type === "sources" && ev.items?.length) {
      for (const item of ev.items.filter((s) => s.check_first)) {
        answer.before(el("p", { class: "notice warn" }, el("strong", {}, item.check_first)));
      }
      sources = el("div", { class: "sources" }, el("strong", {}, t("sources")),
        el("ol", {}, ...ev.items.map((s) =>
          el("li", {}, link(s.url, s.title), s.publisher ? ` (${s.publisher})` : "",
            el("details", {}, el("summary", {}, t("fullGuide")), el("p", {}, s.body))))),
        el("p", { class: "caution" }, t("caution")));
      bot.append(sources);
    } else if (ev.type === "remember") {
      status.remove();
      answer.before(rememberCard(ev));
    } else if (ev.type === "farm") {
      status.remove();
      answer.before(el("div", { class: "amounts farm" }, el("strong", {}, ev.title),
        el("ul", {}, ...ev.lines.map((line) => el("li", {}, line))),
        el("p", { class: "muted" }, ev.note)));
    } else if (ev.type === "amounts") {
      answer.before(el("div", { class: "amounts" }, el("strong", {}, ev.title),
        el("ul", {}, ...ev.lines.map((line) => el("li", {}, line))),
        ev.note ? el("p", { class: "muted" }, ev.note) : null));
    } else if (ev.type === "token") {
      status.remove();
      turn.answer += ev.text;
      renderMarkdown(answer, turn.answer);
    } else if (ev.type === "abstain") {
      turn.ok = false;
      bot.className = "bubble bot abstain";
      answer.textContent = ev.text;
      bot.prepend(el("h2", {}, t("abstainTitle")));
      bot.append(contactList(ev.contacts || []), shareButton(message, false));
    } else if (ev.type === "error") {
      const known = STRINGS[`err_${ev.code}`];
      const detail = state.lang === "en" || !known ? ev.message : ev.code;
      turn.fail(`${known ? t(`err_${ev.code}`) : t("err_internal")} (${detail})`);
    } else if (ev.type === "contacts") {
      bot.append(contactList(ev.contacts || []));
    } else if (ev.type === "done") {
      turn.ended = true;
    }
    pin();
  };
  return turn;
}

function setBusy(busy) {
  state.busy = busy;
  $("#sendBtn").disabled = busy;
  updateMicButton();
}

async function ask(message) {
  message = message.trim();
  if (state.busy || !message) return;
  setBusy(true);
  $("#question").value = "";
  const turn = newTurn(message);
  const form = new FormData();
  form.append("message", message);
  form.append("lang", state.lang);
  form.append("crop", $("#crop").value);
  form.append("history", JSON.stringify(state.history.slice(-6)));
  const controller = new AbortController();
  state.abort = controller;
  $("#announce").textContent = t("thinking");
  try {
    const res = await send("/api/ask", { method: "POST", body: form, signal: controller.signal });
    if (!res.ok) {
      const data = await res.json().catch(() => null);
      turn.fail(data?.error?.code === "busy" ? t("err_busy")
        : `${t("err_internal")} (${data?.error?.message || `HTTP ${res.status}`})`);
    } else {
      await readEvents(res.body, turn.handle);
      if (!turn.ended) turn.fail(t("err_cut"));
    }
  } catch (error) {
    if (controller.signal.aborted) return;
    turn.fail(`${t(turn.answer ? "err_cut" : "err_network")} (${error.message})`);
  } finally {
    turn.finish();
    setBusy(false);
  }
  // Only completed text exchanges are sent back as context.
  if (turn.ok && turn.ended && turn.answer && turn.question) {
    state.history.push({ role: "user", content: turn.question },
      { role: "assistant", content: turn.answer });
    state.history = state.history.slice(-6);
  }
  $("#announce").textContent = turn.ok ? t("answerReady") : "";
}

function renderPresets() {
  const list = PRESETS[$("#crop").value] || [];
  $("#presets").replaceChildren(...list.map((row) => {
    const text = row[LANGS.indexOf(state.lang)];
    return el("button", { type: "button", class: "btn", onclick: () => ask(text) }, text);
  }));
}

function renderCrops() {
  for (const select of [$("#crop"), $("#calCrop")]) {
    const chosen = select.value;
    select.replaceChildren(...state.crops.map((c) =>
      el("option", { value: c.key }, pick(c.display))));
    if (chosen) select.value = chosen;
  }
}

async function loadNudges() {
  const box = $("#nudges");
  try {
    const nudges = await api(`/api/nudges?lang=${state.lang}`);
    const items = nudges.slice(0, 3).map((n) => {
      const crop = state.crops.find((c) => c.key === n.crop);
      const when = t(`nudge_${n.state}`, { n: Math.abs(n.days) });
      return el("p", { class: `notice warn ${n.state}` },
        el("strong", {}, `${crop ? pick(crop.display) : n.crop} · ${when}: `), n.text);
    });
    if (items.length) items.push(el("a", { href: "#farm" }, t("openCalendar")));
    box.replaceChildren(...items);
  } catch (error) {
    box.replaceChildren(el("p", { class: "notice error" }, `${t("failLoad")} (${error.message})`));
  }
}

/* ---------- Voice ---------- */

const voice = { phase: "idle", recorder: null, chunks: [], timer: null, seconds: 0 };

/** Encode mono float samples as a 16-bit PCM WAV blob. */
function encodeWav(samples, rate) {
  const view = new DataView(new ArrayBuffer(44 + samples.length * 2));
  const ascii = (offset, s) => [...s].forEach((c, i) => view.setUint8(offset + i, c.charCodeAt(0)));
  ascii(0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  ascii(8, "WAVEfmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, 1, true); // mono
  view.setUint32(24, rate, true);
  view.setUint32(28, rate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  ascii(36, "data");
  view.setUint32(40, samples.length * 2, true);
  samples.forEach((s, i) => {
    const v = Math.max(-1, Math.min(1, s));
    view.setInt16(44 + i * 2, v < 0 ? v * 0x8000 : v * 0x7fff, true);
  });
  return new Blob([view], { type: "audio/wav" });
}

/** Decode the browser's recording and resample it to 16 kHz mono WAV. */
async function toWav(blob) {
  const ctx = new AudioContext();
  try {
    const decoded = await ctx.decodeAudioData(await blob.arrayBuffer());
    const offline = new OfflineAudioContext(1, Math.ceil(decoded.duration * 16000), 16000);
    const source = offline.createBufferSource();
    source.buffer = decoded;
    source.connect(offline.destination);
    source.start();
    const rendered = await offline.startRendering();
    return encodeWav(rendered.getChannelData(0), 16000);
  } finally {
    ctx.close();
  }
}

/** Put the transcript in the question box. The farmer checks it before sending. */
async function transcribe(wav) {
  const form = new FormData();
  form.append("lang", state.lang);
  form.append("audio", wav, "question.wav");
  try {
    const res = await send("/api/transcribe", { method: "POST", body: form });
    const data = await res.json();
    if (!res.ok) {
      voiceMessage(t(STRINGS[`err_${data.error.code}`] ? `err_${data.error.code}` : "micFailed"));
      return;
    }
    $("#question").value = data.text;
    $("#question").focus();
    voiceMessage(t("checkVoice"));
  } catch {
    voiceMessage(t("err_network"));
  }
}

function voiceMessage(text) {
  $("#voiceStatus").textContent = text;
  $("#voiceStatus").hidden = !text;
}

function updateMicButton() {
  const recording = voice.phase === "recording";
  const button = $("#micBtn");
  button.classList.toggle("recording", recording);
  button.setAttribute("aria-pressed", String(recording));
  button.disabled = voice.phase === "preparing" || (!recording && state.busy);
  $("#micText").textContent = t(recording ? "stopRec" : "speak");
  $("#micCancel").hidden = !recording;
  $("#sendBtn").disabled = state.busy || voice.phase !== "idle";
}

function setPhase(phase) {
  voice.phase = phase;
  updateMicButton();
}

async function startRecording() {
  if (state.health && !state.health.asr_ready) {
    voiceMessage(t("err_asr_unavailable"));
    return;
  }
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
    voiceMessage(t("micUnavailable"));
    return;
  }
  setPhase("preparing");
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    voice.recorder = new MediaRecorder(stream);
    voice.chunks = [];
    voice.recorder.ondataavailable = (e) => voice.chunks.push(e.data);
    voice.recorder.onstop = finishRecording;
    voice.recorder.start();
  } catch (error) {
    stream?.getTracks().forEach((track) => track.stop());
    setPhase("idle");
    voiceMessage(t(error.name === "NotAllowedError" ? "micDenied" : "micUnavailable"));
    return;
  }
  voice.seconds = 0;
  voice.discard = false;
  setPhase("recording");
  voiceMessage(t("recording", { n: 0 }));
  voice.timer = setInterval(() => {
    voice.seconds += 1;
    voiceMessage(t("recording", { n: voice.seconds }));
    if (voice.seconds >= MAX_RECORD_SECONDS) stopRecording();
  }, 1000);
}

function stopRecording(discard = false) {
  if (voice.phase !== "recording") return;
  clearInterval(voice.timer);
  voice.discard = discard;
  setPhase("preparing");
  voice.recorder.stop();
}

async function finishRecording() {
  voice.recorder.stream.getTracks().forEach((track) => track.stop());
  let wav = null;
  voiceMessage(voice.discard ? "" : t("preparing"));
  if (!voice.discard) {
    try {
      wav = await toWav(new Blob(voice.chunks, { type: voice.recorder.mimeType }));
    } catch (error) {
      console.error(error);
      voiceMessage(t("micFailed"));
    }
  }
  if (wav) await transcribe(wav);
  setPhase("idle");
}

/* ---------- Ledger ---------- */

// Sample items are stored in English and shown in the chosen language.
const SAMPLE_ITEMS = {
  "Potato": ["Potato", "आलू", "Aloo"],
  "Seed potato": ["Seed potato", "आलू का बीज", "Aloo ka beej"],
  "Wheat seed": ["Wheat seed", "गेहूँ का बीज", "Gehun ka beej"],
  "DAP": ["DAP", "डीएपी", "DAP"],
  "Urea": ["Urea", "यूरिया", "Urea"],
  "Diesel for the pump": ["Diesel for the pump", "पंप का डीज़ल", "Pump ka diesel"],
};
const isSample = (entry) => entry.created_at === "sample";

function entryItem(entry) {
  const name = (isSample(entry) && SAMPLE_ITEMS[entry.item]?.[LANGS.indexOf(state.lang)]) || entry.item;
  const qty = [entry.quantity, entry.unit].filter((v) => v !== null && v !== "").join(" ");
  const remove = async () => {
    if (!window.confirm(`${t("confirmEntry")}\n${entry.item} ${money(entry.amount)}`)) return;
    try {
      await api(`/api/ledger/${entry.id}`, { method: "DELETE" });
      loadLedger();
    } catch (error) {
      window.alert(`${t("failDelete")} (${error.message})`);
    }
  };
  return el("li", { class: `entry ${entry.type}` },
    el("div", {},
      el("strong", {}, name), qty ? ` · ${qty}` : "",
      isSample(entry) ? el("span", { class: "tag" }, t("sample")) : null,
      el("div", { class: "muted" }, `${fmtDate(entry.date)} · ${t(entry.type)}`)),
    el("span", { class: "money" }, money(entry.amount)),
    el("button", { type: "button", class: "btn danger",
      "aria-label": `${t("del")}: ${entry.item} ${money(entry.amount)}`, onclick: remove }, t("del")));
}

async function clearSamples() {
  try {
    const { entries } = await api("/api/ledger");
    for (const entry of entries.filter(isSample)) {
      await api(`/api/ledger/${entry.id}`, { method: "DELETE" });
    }
  } catch (error) {
    showError($("#appError"), t("failDelete"), error);
  }
  loadLedger();
}

async function loadLedger() {
  const list = $("#entries");
  try {
    const { summary, entries } = await api("/api/ledger");
    $("#sumIncome").textContent = money(summary.income);
    $("#sumExpense").textContent = money(summary.expense);
    $("#sumBalance").textContent = money(summary.balance);
    $("#sampleNote").hidden = !entries.some(isSample);
    list.replaceChildren(...(entries.length ? entries.map(entryItem)
      : [el("li", { class: "empty" }, t("noEntries"))]));
  } catch (error) {
    ["#sumIncome", "#sumExpense", "#sumBalance"].forEach((id) => { $(id).textContent = "-"; });
    list.replaceChildren(el("li", { class: "notice error", role: "alert" },
      `${t("failLoad")} (${error.message})`));
  }
}

function renderParsed() {
  const parsed = state.parsed;
  if (!parsed) return;
  $("#parseMethod").textContent = t(`method_${parsed.method === "llm" ? "llm" : "rules"}`);
  const warnings = parsed.warnings || [];
  $("#parseWarnings").replaceChildren(...warnings.map((w) => el("li", {}, t(`warn_${w}`))));
  $("#parseWarnings").hidden = !warnings.length;
}

async function parseLedger(event) {
  event.preventDefault();
  const text = $("#ledgerText").value.trim();
  if (!text || state.parsing) return;
  state.parsing = true;
  const button = event.target.querySelector("button");
  button.disabled = true;
  button.textContent = t("parsing");
  $("#parseError").hidden = true;
  $("#ledgerOk").hidden = true;
  closeEntryForm();
  try {
    const parsed = await api("/api/ledger/parse", { method: "POST", json: { text } });
    state.parsed = parsed;
    const form = $("#entryForm");
    for (const name of ["date", "type", "item", "quantity", "unit", "amount"]) {
      // namedItem, because elements.item is a built-in method of the collection.
      form.elements.namedItem(name).value = parsed[name] ?? "";
    }
    renderParsed();
    form.hidden = false;
    form.elements.date.focus();
  } catch (error) {
    showError($("#parseError"), t("failParse"), error);
  } finally {
    state.parsing = false;
    button.disabled = false;
    button.textContent = t("parse");
  }
}

function closeEntryForm() {
  state.parsed = null;
  $("#entryForm").hidden = true;
  $("#saveError").hidden = true;
}

async function saveEntry(event) {
  event.preventDefault();
  if (state.saving) return;
  state.saving = true;
  $("#saveBtn").disabled = true;
  $("#saveError").hidden = true;
  const data = Object.fromEntries(new FormData(event.target));
  data.quantity = data.quantity === "" ? null : Number(data.quantity);
  data.amount = Number(data.amount);
  try {
    await api("/api/ledger", { method: "POST", json: data });
    closeEntryForm();
    $("#ledgerText").value = "";
    $("#ledgerOk").textContent = t("saved");
    $("#ledgerOk").hidden = false;
    loadLedger();
  } catch (error) {
    showError($("#saveError"), t("failSave"), error);
  } finally {
    state.saving = false;
    $("#saveBtn").disabled = false;
  }
}

/* ---------- Calendar ---------- */

/** Run a calendar change, then redraw; failures are shown to the user. */
async function changeCalendar(path, options, failKey) {
  try {
    await api(path, options);
  } catch (error) {
    window.alert(`${t(failKey)} (${error.message})`);
  }
  await loadCalendars();
  loadFarm();
  loadNudges();
}

function taskItem(task) {
  const setStatus = (status) =>
    changeCalendar(`/api/tasks/${task.id}`, { method: "PATCH", json: { status } }, "failSave");
  const check = el("input", { type: "checkbox",
    onchange: (e) => setStatus(e.target.checked ? "done" : "pending") });
  check.checked = task.status === "done";
  const skipped = task.status === "skipped";
  const range = task.window_start && task.window_end
    ? ` (${fmtDate(task.window_start)} - ${fmtDate(task.window_end)})` : "";
  return el("li", { class: task.status },
    el("label", { class: "task" }, check, el("span", { class: "task-label" },
      el("strong", {}, pick(task.action)),
      skipped ? ` · ${t("skipped")}` : "",
      el("div", { class: "muted" }, `${fmtDate(task.target_date)}${range}`),
      el("div", {}, pick(task.advice)))),
    task.status === "done" ? null : el("button", { type: "button", class: "btn",
      onclick: () => setStatus(skipped ? "pending" : "skipped") },
    t(skipped ? "unskipTask" : "skipTask")));
}

// Where the day numbers in crop_calendar.json come from.
const CALENDAR_SOURCES = {
  wheat: [["https://iiwbr.org.in/wp-content/uploads/2023/08/EB-52-Wheat-Cultivation-in-India-Pocket-Guide.pdf",
    "Wheat Cultivation in India: Pocket Guide (ICAR-IIWBR)"]],
  potato: [["https://epubs.icar.org.in/index.php/PotatoJ/article/download/136097/51533/543589",
    "Potato Journal (ICAR)"],
  ["https://agriculture.vikaspedia.in/viewcontent/agriculture/crop-production/package-of-practices/vegetables-1/potato?lgn=en",
    "Vikaspedia"]],
};

const openTasks = new Set(); // fields whose full calendar stays open when the page is redrawn

function calendarCard(cal) {
  const crop = state.crops.find((c) => c.key === cal.crop);
  const title = [crop ? pick(crop.display) : cal.crop, cal.variety].filter(Boolean).join(" · ");
  const date = el("input", { type: "date", value: cal.sow_date, required: "" });
  const path = `/api/calendars/${cal.id}`;
  const tasks = [...cal.tasks].sort((a, b) => a.target_date.localeCompare(b.target_date));
  return el("article", { class: "card" },
    el("h2", {}, title, cal.sample ? el("span", { class: "tag" }, t("sampleField")) : null),
    areaText(cal) ? el("p", { class: "muted" }, `${t("area")}: ${areaText(cal)}`) : null,
    wateringBox(cal),
    el("form", { class: "row cal-edit", onsubmit: (e) => {
      e.preventDefault();
      const land = new FormData(e.target);
      const area = land.get("area") === "" ? null : Number(land.get("area"));
      changeCalendar(path, { method: "PATCH", json: { sow_date: date.value, area,
        area_unit: area ? land.get("area_unit") : null } }, "failSave");
    } },
    el("label", {}, t("sowDate"), date),
    ...areaInputs(cal),
    el("button", { type: "submit", class: "btn" }, t("saveChanges")),
    el("button", { type: "button", class: "btn danger", "aria-label": `${t("del")}: ${title}`,
      onclick: () => {
        if (!window.confirm(`${t("confirmCalendar")}\n${title}`)) return;
        changeCalendar(path, { method: "DELETE" }, "failDelete");
      } }, t("del"))),
    el("details", { class: "all-tasks", open: openTasks.has(cal.id) ? "" : null,
      ontoggle: (e) => openTasks[e.target.open ? "add" : "delete"](cal.id) },
    el("summary", {}, t("allTasks")),
    el("ol", { class: "timeline" }, ...tasks.map(taskItem))),
    el("p", { class: "muted basis" }, `${t("calSource")} `,
      ...(CALENDAR_SOURCES[cal.crop] || []).flatMap(([url, name], n) => [n ? ", " : "", link(url, name)]),
      `. ${t("calLimit")}`));
}

async function loadCalendars() {
  const box = $("#calendars");
  try {
    const calendars = await api("/api/calendars");
    box.replaceChildren(...(calendars.length ? calendars.map(calendarCard)
      : [el("p", { class: "empty" }, t("noCalendars"))]));
  } catch (error) {
    box.replaceChildren(el("p", { class: "notice error", role: "alert" },
      `${t("failLoad")} (${error.message})`));
  }
}

async function createCalendar(event) {
  event.preventDefault();
  const form = event.target;
  const button = form.querySelector("button[type=submit]");
  if (button.disabled) return;
  button.disabled = true;
  $("#calError").hidden = true;
  try {
    const data = Object.fromEntries(new FormData(form));
    data.area = data.area === "" ? null : Number(data.area);
    if (!data.area) data.area_unit = null;
    await api("/api/calendars", { method: "POST", json: data });
    form.elements.variety.value = "";
    form.elements.area.value = "";
    await loadCalendars();
    loadNudges();
  } catch (error) {
    showError($("#calError"), t("failSave"), error);
  } finally {
    button.disabled = false;
  }
}

/* ---------- Profile, settings, language ---------- */

function renderHeader() {
  const p = state.profile;
  $("#place").textContent = p ? [p.name, p.district].filter(Boolean).join(" · ") : "";
}

function applyLanguage(lang) {
  state.lang = LANGS.includes(lang) ? lang : "hi";
  document.documentElement.lang = state.lang === "hinglish" ? "hi-Latn" : state.lang;
  for (const node of document.querySelectorAll("[data-i18n]")) node.textContent = t(node.dataset.i18n);
  for (const node of document.querySelectorAll("[data-i18n-ph]")) node.placeholder = t(node.dataset.i18nPh);
  for (const node of document.querySelectorAll("[data-i18n-label]")) {
    node.setAttribute("aria-label", t(node.dataset.i18nLabel));
  }
  $("#language").value = state.lang;
  $("#profileTitle").textContent = t(state.profile ? "settings" : "onboardTitle");
  for (const button of document.querySelectorAll(".langs button")) {
    button.setAttribute("aria-pressed", String(button.dataset.lang === state.lang));
  }
  renderCrops();
  renderPresets();
  renderParsed();
  voiceMessage("");
  updateMicButton();
}

/** Change the language from the header, and remember it. */
async function chooseLanguage(lang) {
  store.set("lang", lang);
  applyLanguage(lang);
  refresh();
  if (!state.profile) return;
  state.profile = { ...state.profile, language: lang };
  try {
    await api("/api/profile", { method: "PUT", json: state.profile });
  } catch (error) {
    showError($("#appError"), t("failSave"), error);
  }
}

/** The CSV needs the visitor ID, which a plain link cannot send. */
async function exportCsv(event) {
  event.preventDefault();
  try {
    const res = await send("/api/ledger/export");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const url = URL.createObjectURL(await res.blob());
    el("a", { href: url, download: "kisan-ledger.csv" }).click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  } catch (error) {
    showError($("#appError"), t("failLoad"), error);
  }
}

/** Reload everything whose text or data depends on language or stored data. */
function refresh() {
  loadNudges();
  loadView(currentView());
}

function openProfile() {
  const form = $("#profileForm");
  const p = state.profile;
  if (p) {
    for (const name of ["name", "district", "state"]) form.elements[name].value = p[name] || "";
  }
  $("#closeProfile").hidden = !p;
  $("#dangerZone").hidden = !p;
  $("#profileIntro").hidden = Boolean(p);
  $("#profileError").hidden = true;
  $("#profileTitle").textContent = t(p ? "settings" : "onboardTitle");
  $("#profileDialog").showModal();
}

async function saveProfile(event) {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(event.target));
  try {
    const saved = await api("/api/profile", { method: "PUT", json: data });
    state.profile = saved || data;
    $("#profileDialog").close();
    renderHeader();
    applyLanguage(data.language);
    refresh();
  } catch (error) {
    showError($("#profileError"), t("failSave"), error);
  }
}

function resetChat() {
  state.abort?.abort();
  state.history = [];
  $("#chat").replaceChildren();
  document.body.classList.remove("chatting", "urgent");
  setScene();
}

async function resetAll() {
  if (!window.confirm(t("confirmReset"))) return;
  try {
    await api("/api/data", { method: "DELETE" });
  } catch (error) {
    showError($("#profileDialog").open ? $("#profileError") : $("#appError"), t("failDelete"), error);
    return;
  }
  state.profile = null;
  state.cropAge = null;
  $("#farmForm").reset();
  resetChat();
  closeEntryForm();
  stopRecording(true);
  $("#question").value = "";
  $("#ledgerText").value = "";
  $("#ledgerOk").hidden = true;
  $("#profileForm").reset();
  $("#profileDialog").close();
  renderHeader();
  applyLanguage(state.lang);
  refresh();
  if (!state.health?.public) openProfile();
}

/* ---------- Routing and startup ---------- */

const VIEWS = ["ask", "ledger", "farm", "contacts"];

function currentView() {
  const name = location.hash.slice(1);
  return VIEWS.includes(name) ? name : "ask";
}

function loadView(name) {
  if (name === "ledger") loadLedger();
  if (name === "farm") {
    loadCalendars();
    loadFarm();
  }
  if (name === "contacts") loadContacts();
}

function showView() {
  const name = currentView();
  for (const view of VIEWS) $(`#view-${view}`).hidden = view !== name;
  for (const tab of document.querySelectorAll(".tabs a")) {
    if (tab.hash === `#${name}`) tab.setAttribute("aria-current", "page");
    else tab.removeAttribute("aria-current");
  }
  document.body.dataset.view = name;
  setScene();
  if (name === "ask") {
    loadNudges();
    loadCropAge();
  }
  loadView(name);
  window.scrollTo(0, 0);
}

function bindEvents() {
  new ResizeObserver(([dock]) => {
    $("#view-ask").style.setProperty("--dock", `${dock.target.offsetHeight}px`);
    setScene();
  }).observe($(".dock"));
  for (const button of document.querySelectorAll(".langs button")) {
    button.addEventListener("click", () => chooseLanguage(button.dataset.lang));
  }
  $("#exportCsv").addEventListener("click", exportCsv);
  $("#clearSamples").addEventListener("click", clearSamples);
  $("#publicReset").addEventListener("click", resetAll);
  window.addEventListener("hashchange", showView);
  window.addEventListener("resize", setScene);
  // The skip link must not change the hash-based route.
  $(".skip").addEventListener("click", (e) => { e.preventDefault(); $("#main").focus(); });
  $("#askForm").addEventListener("submit", (e) => {
    e.preventDefault();
    ask($("#question").value);
  });
  $("#question").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
      e.preventDefault();
      if (voice.phase === "idle") ask($("#question").value);
    }
  });
  $("#micBtn").addEventListener("click", () =>
    voice.phase === "recording" ? stopRecording() : startRecording());
  $("#micCancel").addEventListener("click", () => stopRecording(true));
  $("#crop").addEventListener("change", () => {
    state.history = [];
    renderPresets();
  });
  $("#parseForm").addEventListener("submit", parseLedger);
  $("#entryForm").addEventListener("submit", saveEntry);
  $("#discardBtn").addEventListener("click", closeEntryForm);
  $("#calForm").addEventListener("submit", createCalendar);
  $("#settingsBtn").addEventListener("click", openProfile);
  $("#closeProfile").addEventListener("click", () => $("#profileDialog").close());
  $("#profileForm").addEventListener("submit", saveProfile);
  $("#resetBtn").addEventListener("click", resetAll);
  $("#language").addEventListener("change", (e) => {
    applyLanguage(e.target.value);
    refresh();
  });
  // Onboarding cannot be dismissed; settings restore the saved language when closed unsaved.
  $("#profileDialog").addEventListener("cancel", (e) => { if (!state.profile) e.preventDefault(); });
  $("#profileDialog").addEventListener("close", () => {
    const saved = state.profile?.language;
    if (saved && saved !== state.lang) {
      applyLanguage(saved);
      refresh();
    }
  });
}

let scene = null;

/** The village is scenery for the web demo on a wide screen. The app on a phone, or on the farmer's
    own computer, stays plain. */
const wide = matchMedia("(min-width: 64rem) and (min-height: 36.01rem)");

function sceneShape() {
  const chatting = document.body.classList.contains("chatting");
  const column = () => {
    const box = $("#askForm").getBoundingClientRect();
    return [box.left, box.right];
  };
  return chatting ? { village: { field: 17, column }, height: 11, bund: 9 }
    : { village: { field: 26, column }, height: 24, bund: 15 };
}

function setScene() {
  const show = Boolean(state.health?.public) && wide.matches;
  document.body.classList.toggle("scenic", show);
  if (!show || currentView() !== "ask") return;
  if (scene) scene.set(sceneShape());
  else startScene();
}

/** The field shows the visitor's own crop once a calendar exists. */
function startScene() {
  scene = createScene($("#scene"), {
    ...sceneShape(), px: 2, farmerScale: 2,
    // The farmer steps out of the field, into the yard, when the conversation starts.
    farmerX: () => {
      const [left, right] = sceneShape().village.column();
      const x = document.body.classList.contains("chatting") ? right + 60 : right - (right - left) * 0.12;
      return Math.min(x, window.innerWidth - 60) / window.innerWidth;
    },
    stage: () => Math.max(0.04, Math.min(1, state.cropAge ?? 0.8)),
    busy: () => state.busy,
    visible: () => currentView() === "ask" && wide.matches,
  });
}

async function loadCropAge() {
  // The sample field must not change the scenery: the demo keeps its grown crop.
  const [newest] = (await api("/api/calendars").catch(() => [])).filter((c) => !c.sample);
  if (!newest) { state.cropAge = null; return; }
  const days = (Date.now() - new Date(`${newest.sow_date}T00:00:00`)) / 86400000;
  state.cropAge = days / (newest.crop === "wheat" ? 122 : 100);
  scene?.redraw();
}

async function start() {
  bindEvents();
  resetChat();
  applyLanguage(state.lang);
  $("#calForm").elements.sow_date.value = today();
  const [health, profile, crops] = await Promise.allSettled(
    [api("/api/health"), api("/api/profile"), api("/api/crops")]);
  if (health.status === "fulfilled") {
    state.health = health.value;
    $("#publicNote").hidden = !health.value.public;
    $("#askNote").hidden = !health.value.public;
    $("#settingsBtn").hidden = health.value.public;
    $("#demoBadge").hidden = health.value.mode !== "demo";
  }
  if (crops.status === "fulfilled") state.crops = crops.value;
  if (profile.status === "fulfilled") state.profile = profile.value;
  renderHeader();
  applyLanguage(state.profile?.language || store.get("lang") || (state.health?.public ? "en" : state.lang));
  const failed = [health, profile, crops].find((r) => r.status === "rejected");
  if (failed) showError($("#appError"), t("failLoad"), failed.reason);
  else if (health.value.mode !== "demo" && !health.value.model_ready) {
    showError($("#appError"), t("notReady"));
  }
  showView();
  if (profile.status === "fulfilled" && !profile.value && !state.health?.public) openProfile();
}

// farm.js loads after this file and adds its strings and events before the page starts.
document.addEventListener("DOMContentLoaded", () => {
  bindFarmEvents();
  start();
});
