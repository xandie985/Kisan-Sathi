"use strict";
/* My farm: land, watering log, what is remembered, and sharing details for help.
   Uses the helpers in app.js. Nothing is saved or sent without the farmer's tap. */

const FARM_STRINGS = {
  farmTitle: ["My farm", "मेरा खेत", "Mera khet"],
  farmIntro: ["Tell it once, and the answers use your own dates and land.",
    "एक बार बताइए, फिर जवाब आपकी तारीख और ज़मीन के हिसाब से मिलेंगे।",
    "Ek baar batayein, phir jawab aapki tareekh aur zameen ke hisaab se milenge."],
  landTitle: ["About your land", "आपकी ज़मीन", "Aapki zameen"],
  bighaSize: ["How many bigha make 1 acre in your village?", "आपके गाँव में 1 एकड़ में कितने बीघा होते हैं?",
    "Aapke gaon mein 1 acre mein kitne bigha hote hain?"],
  water: ["Where does your water come from?", "पानी कहाँ से आता है?", "Paani kahan se aata hai?"],
  memoryOn: ["Use my farm details in answers", "जवाब में मेरे खेत की जानकारी इस्तेमाल करें",
    "Jawab mein mere khet ki jaankari istemal karein"],
  area: ["Land", "ज़मीन", "Zameen"],
  unit: ["Unit", "इकाई", "Unit"],
  unit_acre: ["acre", "एकड़", "acre"],
  unit_hectare: ["hectare", "हेक्टेयर", "hectare"],
  unit_bigha: ["bigha", "बीघा", "bigha"],
  sampleField: ["Sample", "नमूना", "Sample"],
  sampleFarmNote: ["The sample field is made up, to show how it works.",
    "नमूना खेत काल्पनिक है, सिर्फ़ तरीका दिखाने के लिए।", "Sample khet banaya hua hai, sirf tareeka dikhane ke liye."],
  wateredToday: ["I watered today", "आज सिंचाई की", "Aaj sinchai ki"],
  wateredOn: ["Watered on", "सिंचाई की तारीख", "Sinchai ki tareekh"],
  addWatering: ["Add", "जोड़ें", "Jodein"],
  waterings: ["Waterings", "सिंचाई", "Sinchai"],
  noWaterings: ["No watering recorded yet.", "अभी कोई सिंचाई दर्ज नहीं।", "Abhi koi sinchai darj nahi."],
  saveChanges: ["Save changes", "बदलाव सेव करें", "Badlav save karein"],
  memoryTitle: ["What the app remembers", "ऐप को क्या याद है", "App ko kya yaad hai"],
  memoryLocal: ["Saved on this device only.", "सिर्फ़ इसी फ़ोन या कंप्यूटर में सेव है।",
    "Sirf isi phone ya computer mein save hai."],
  memoryServer: ["In this public demo it is kept on the server, apart from other visitors, and deleted after a day without use.",
    "इस सार्वजनिक डेमो में यह सर्वर पर, दूसरों से अलग, रहता है और एक दिन इस्तेमाल न होने पर मिट जाता है।",
    "Is public demo mein yeh server par, doosron se alag, rehta hai aur ek din istemal na hone par mit jaata hai."],
  remembered: ["{fields} field(s), {waterings} watering(s), {entries} ledger entries.",
    "{fields} खेत, {waterings} सिंचाई, {entries} बहीखाता प्रविष्टियाँ।",
    "{fields} khet, {waterings} sinchai, {entries} ledger entries."],
  forgetMe: ["Forget my name and district", "मेरा नाम और ज़िला भूल जाएँ", "Mera naam aur zila bhool jayein"],
  rememberAsk: ["Save this to My farm?", "इसे 'मेरा खेत' में सेव करें?", "Ise 'Mera khet' mein save karein?"],
  rememberYes: ["Yes, save", "हाँ, सेव करें", "Haan, save karein"],
  rememberNo: ["No", "नहीं", "Nahi"],
  rememberDone: ["Saved. You can change or delete it in My farm.",
    "सेव हो गया। 'मेरा खेत' में बदल या हटा सकते हैं।", "Save ho gaya. 'Mera khet' mein badal ya hata sakte hain."],
  notSaved: ["Not saved.", "सेव नहीं किया।", "Save nahi kiya."],
  shareTitle: ["Share my details for help", "मदद के लिए अपनी जानकारी भेजें", "Madad ke liye apni jaankari bhejein"],
  shareIntro: ["Choose what to include, check the message, then send it to someone you trust or your KVK. Nothing is sent by itself.",
    "क्या भेजना है चुनें, संदेश जाँचें, फिर किसी भरोसेमंद या अपने केवीके को भेजें। अपने आप कुछ नहीं जाता।",
    "Kya bhejna hai chunein, message jaanchein, phir kisi bharosemand ya apne KVK ko bhejein. Apne aap kuch nahi jaata."],
  shareName: ["Name", "नाम", "Naam"],
  sharePlace: ["District", "ज़िला", "Zila"],
  shareCrop: ["My crop and land", "मेरी फसल और ज़मीन", "Meri fasal aur zameen"],
  shareProblem: ["What is wrong?", "क्या दिक्कत है?", "Kya dikkat hai?"],
  shareMessage: ["Message (you can edit it)", "संदेश (बदल सकते हैं)", "Message (badal sakte hain)"],
  shareHelp: ["I need help, please call me.", "मुझे मदद चाहिए, कृपया फ़ोन करें।", "Mujhe madad chahiye, kripya phone karein."],
  msgName: ["Name: {v}", "नाम: {v}", "Naam: {v}"],
  msgPlace: ["Place: {v}", "जगह: {v}", "Jagah: {v}"],
  msgCrop: ["Crop: {v}", "फसल: {v}", "Fasal: {v}"],
  msgSown: ["sown {d} ({n} days)", "बुवाई {d} ({n} दिन)", "buwai {d} ({n} din)"],
  msgWater: ["water: {v}", "पानी: {v}", "paani: {v}"],
  msgProblem: ["Problem: {v}", "दिक्कत: {v}", "Dikkat: {v}"],
  copy: ["Copy", "कॉपी करें", "Copy karein"],
  copied: ["Copied.", "कॉपी हो गया।", "Copy ho gaya."],
  otherApp: ["Other apps", "दूसरे ऐप", "Doosre app"],
  close: ["Close", "बंद करें", "Band karein"],
};
Object.assign(STRINGS, FARM_STRINGS);

const areaText = (field) => (field.area ? `${field.area} ${t(`unit_${field.area_unit}`)}` : "");

const unitOptions = (chosen) => ["acre", "bigha", "hectare"].map((unit) => {
  const option = el("option", { value: unit }, t(`unit_${unit}`));
  option.selected = unit === (chosen || "acre");
  return option;
});

/** Inputs for the land of one field. */
function areaInputs(field) {
  const area = el("input", { type: "number", name: "area", min: "0.05", max: "1000", step: "any",
    inputmode: "decimal", value: field?.area ?? "" });
  const unit = el("select", { name: "area_unit" }, ...unitOptions(field?.area_unit));
  return [el("label", {}, t("area"), area), el("label", {}, t("unit"), unit)];
}

/** The watering log of one field. */
function wateringBox(field) {
  const path = `/api/calendars/${field.id}/waterings`;
  const add = (date) => changeCalendar(path, { method: "POST", json: { date } }, "failSave");
  const date = el("input", { type: "date", value: today(), min: field.sow_date, max: today(), required: "" });
  return el("div", { class: "waterings" },
    el("button", { type: "button", class: "btn primary", onclick: () => add(today()) }, t("wateredToday")),
    el("form", { class: "row cal-edit", onsubmit: (e) => { e.preventDefault(); add(date.value); } },
      el("label", {}, t("wateredOn"), date),
      el("button", { type: "submit", class: "btn" }, t("addWatering"))),
    el("h3", {}, t("waterings")),
    field.waterings.length
      ? el("ul", { class: "chips" }, ...field.waterings.map((w) => el("li", {}, fmtDate(w.date),
        el("button", { type: "button", class: "link", "aria-label": `${t("del")}: ${fmtDate(w.date)}`,
          onclick: () => changeCalendar(`/api/waterings/${w.id}`, { method: "DELETE" }, "failDelete") },
        t("del")))))
      : el("p", { class: "muted" }, t("noWaterings")));
}

async function loadFarm() {
  try {
    const [farm, calendars, ledger] = await Promise.all(
      [api("/api/farm"), api("/api/calendars"), api("/api/ledger")]);
    const form = $("#farmForm");
    form.elements.bigha_per_acre.value = farm.bigha_per_acre ?? "";
    form.elements.water_source.value = farm.water_source;
    form.elements.memory.checked = farm.memory;
    const own = calendars.filter((c) => !c.sample);
    $("#remembered").textContent = t("remembered", {
      fields: own.length,
      waterings: own.reduce((n, c) => n + c.waterings.length, 0),
      entries: ledger.entries.filter((e) => e.created_at !== "sample").length,
    });
    $("#memoryWhere").textContent = t(state.health?.public ? "memoryServer" : "memoryLocal");
    $("#sampleFarmNote").hidden = !calendars.some((c) => c.sample);
    $("#forgetMe").hidden = !state.profile;
  } catch (error) {
    showError($("#appError"), t("failLoad"), error);
  }
}

async function saveFarm(event) {
  event.preventDefault();
  const form = event.target;
  const bigha = form.elements.bigha_per_acre.value;
  $("#farmOk").hidden = true;
  try {
    await api("/api/farm", { method: "PUT", json: {
      bigha_per_acre: bigha === "" ? null : Number(bigha),
      water_source: form.elements.water_source.value,
      memory: form.elements.memory.checked,
    } });
    $("#farmOk").textContent = t("saved");
    $("#farmOk").hidden = false;
  } catch (error) {
    showError($("#appError"), t("failSave"), error);
  }
}

async function forgetMe() {
  try {
    await api("/api/profile", { method: "DELETE" });
  } catch (error) {
    showError($("#appError"), t("failDelete"), error);
    return;
  }
  state.profile = null;
  $("#profileForm").reset();
  renderHeader();
  loadFarm();
}

/** "Save this?" under the farmer's own words. */
function rememberCard(ev) {
  const card = el("div", { class: "amounts remember" });
  const done = (key) => card.replaceChildren(el("p", {}, t(key)));
  const save = async (button) => {
    button.disabled = true;
    const { calendar_id: id, ...body } = ev.payload;
    const path = ev.kind === "sowing" ? "/api/calendars" : `/api/calendars/${id}/waterings`;
    try {
      await api(path, { method: "POST", json: ev.kind === "sowing" ? { ...body, variety: "" } : body });
      done("rememberDone");
      loadCropAge();
      loadNudges();
    } catch (error) {
      button.disabled = false;
      card.append(el("p", { class: "notice error", role: "alert" }, `${t("failSave")} (${error.message})`));
    }
  };
  card.append(el("strong", {}, ev.text), el("p", {}, t("rememberAsk")),
    el("div", { class: "row" },
      el("button", { type: "button", class: "btn primary", onclick: (e) => save(e.target) }, t("rememberYes")),
      el("button", { type: "button", class: "btn", onclick: () => done("notSaved") }, t("rememberNo"))));
  return card;
}

/* ---------- Share details ---------- */

const share = { fields: [], water: "" };

function shareText() {
  const form = $("#shareForm");
  const lines = [t("shareHelp")];
  const p = state.profile;
  const add = (on, key, value) => { if (on && value) lines.push(t(key, { v: value })); };
  add(form.elements.with_name.checked, "msgName", p?.name);
  add(form.elements.with_place.checked, "msgPlace", p && [p.district, p.state].filter(Boolean).join(", "));
  if (form.elements.with_crop.checked) {
    for (const field of share.fields) {
      const crop = state.crops.find((c) => c.key === field.crop);
      const days = Math.floor((Date.now() - new Date(`${field.sow_date}T00:00:00`)) / 86400000);
      add(true, "msgCrop", [crop ? pick(crop.display) : field.crop, field.variety, areaText(field),
        t("msgSown", { d: fmtDate(field.sow_date), n: days }),
        share.water && t("msgWater", { v: share.water })].filter(Boolean).join(", "));
    }
  }
  add(true, "msgProblem", form.elements.problem.value.trim());
  return lines.join("\n");
}

function updateShare() {
  $("#shareMessage").value = shareText();
  updateShareLinks();
}

function updateShareLinks() {
  const text = encodeURIComponent($("#shareMessage").value);
  $("#shareWhatsapp").href = `https://wa.me/?text=${text}`;
  $("#shareSms").href = `sms:?&body=${text}`;
}

/** `problem` is what the farmer typed. An urgent request starts with less in it. */
async function openShare(problem = "", urgent = false) {
  const [calendars, farm] = await Promise.all([
    api("/api/calendars").catch(() => []), api("/api/farm").catch(() => null)]);
  // Made-up fields must never go into a real message.
  share.fields = calendars.filter((c) => !c.sample);
  share.water = farm?.water_source || "";
  const form = $("#shareForm");
  form.reset();
  form.elements.with_crop.checked = !urgent && share.fields.length > 0;
  form.elements.with_crop.disabled = !share.fields.length;
  for (const name of ["with_name", "with_place"]) {
    form.elements[name].closest("label").hidden = !state.profile;
    form.elements[name].checked = Boolean(state.profile);
  }
  form.elements.problem.value = problem;
  $("#shareStatus").textContent = "";
  $("#shareNative").hidden = !navigator.share;
  updateShare();
  $("#shareDialog").showModal();
}

const shareButton = (problem, urgent) => el("button", { type: "button", class: "btn share",
  onclick: () => openShare(problem, urgent) }, t("shareTitle"));

function bindFarmEvents() {
  $("#farmForm").addEventListener("submit", saveFarm);
  $("#forgetMe").addEventListener("click", forgetMe);
  $("#deleteAll").addEventListener("click", resetAll);
  $("#shareOpen").addEventListener("click", () => openShare());
  $("#shareForm").addEventListener("submit", (e) => e.preventDefault());
  $("#shareForm").addEventListener("input", (e) => {
    if (e.target.id === "shareMessage") updateShareLinks();
    else updateShare();
  });
  $("#shareClose").addEventListener("click", () => $("#shareDialog").close());
  $("#shareCopy").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("#shareMessage").value);
      $("#shareStatus").textContent = t("copied");
    } catch {
      $("#shareMessage").select();
    }
  });
  $("#shareNative").addEventListener("click", () =>
    navigator.share({ text: $("#shareMessage").value }).catch(() => {}));
}
