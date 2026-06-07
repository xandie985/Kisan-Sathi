# Kisan Sathi — Edge / Mobile Build Plan
**Track: Backyard AI · Primary objective: runs on a Pixel 10 via a Gradio interface with a local edge LLM, offline.**

> ⚠️ Still GATED: build only if there is a specific real farmer who will use it and appear in the demo video.

---

## Revised Architecture (read first)

**One codebase, two deployment targets:**

| Target | Role | Model backend |
|--------|------|---------------|
| **HF Space** | The submission judges click (required by the rules) | `llama-cpp-python` loading the Gemma 4 E2B GGUF in-process on Space compute |
| **Pixel 10 (Termux)** | The real-use demo, fully offline | Gradio runs in Termux, calls **Ollama** on `localhost:11434`; phone browser opens `localhost:7860` |

**The spine — a backend abstraction.** All inference goes through one function so the app is identical on both targets:

```python
# src/llm.py
def generate(prompt: str, system: str = "", stream: bool = True): ...
# Selected by env var: BACKEND=llama_cpp (Space) | BACKEND=ollama (phone)
```

**Carry-forward device constraints (from the Pixel 10 research — non-negotiable):**
- Ollama call must pass `think=False` (E2B defaults thinking ON → 10–30× slower).
- LiteRT/GPU path: MTP / speculative decoding **OFF** (PowerVR regression, 2.9× slower).
- Budget RAM for the 16GB variant if using E4B; E2B is the safe default on either.

**Model:** `Gemma 4 E2B` (~5.1B total, multimodal incl. native audio) — primary. Document the param count in the README (judging criterion). Fallback: `CohereLabs/tiny-aya-global` (3.35B) only if E2B underperforms in the farmer's specific language.

---

## Phase 0 — De-risk the Edge (Day 1)
**Goal: prove the riskiest thing works before building any feature — model + Gradio, offline, on the actual phone.** Do not start Phase 1 until this passes.

- [ ] Install Termux (from F-Droid/GitHub, not Play Store) on the Pixel 10; `pkg upgrade`; set up Ollama (via Tur-repo or proot-Ubuntu).
- [ ] `ollama pull gemma4:e2b`; confirm it generates with `think=False`; note tokens/sec (expect ~8–9 tok/s, MTP off).
- [ ] Run a 10-line `gr.ChatInterface` **in Termux** that calls `localhost:11434`; open `localhost:7860` in the phone browser; **turn on airplane mode and confirm a chat still works.** This is the whole objective in miniature.
- [ ] Stand up the HF Space skeleton: `llama-cpp-python` loads the E2B GGUF in-process, responds to one prompt.
- [ ] Write `src/llm.py` `generate()` with both backends behind the env var.
- [ ] **Language gate:** ask the farmer's 5 most common real questions in their language on the device; judge if quality is usable. If not → switch to Tiny Aya regional variant now.

**Gate:** an offline chat works on the phone AND the Space loads the same model.

---

## Phase 1 — Minimal: The Personal Terminal (Days 2–3)
**Goal: the farmer can set their context and get one grounded answer, offline, on the phone.**

- [ ] Region selector: State → District → Crop, persisted in `gr.State` + a local JSON. (First 10 seconds of the demo; makes it personal.)
- [ ] Mobile-first layout in `gr.Blocks`: large tap targets, high contrast, large fonts, correct script font for the language.
- [ ] **Ask** working end-to-end with the region/crop injected into the system prompt (no RAG yet — a small pre-loaded text stub is fine to prove the loop).
- [ ] Deploy to the Space; open the Space URL on the phone browser to confirm the mobile layout holds.

**Gate:** farmer picks region → asks one question → gets a relevant answer, offline on the phone.

**Cut from this phase (no value yet):** RAG, ledger, contacts, voice. They come next, in priority order.

---

## Phase 2 — MVP: The Three Real Features (Days 4–6)
**Goal: the complete loop the demo video is built from. Everything here is demo-critical.**

- [ ] **RAG (the credibility core):** embed the regional guide corpus with `all-MiniLM-L6-v2`; on each question, retrieve top-k chunks → ground the answer. Show the source snippet so the farmer can trust it.
- [ ] **Ledger (the standout feature):** free-text entry → model extracts `{date, item, qty, price}` via few-shot prompting → farmer confirms/corrects in a small form → append to a local CSV. Build the few-shot examples in the farmer's own language.
- [ ] **Monthly summary table** generated from the CSV (`gr.DataFrame`). Turns the ledger into a visible payoff.
- [ ] **Verified contact directory:** static list of real local agri-officer numbers; tappable. Safety-critical answers route here, never to the model.
- [ ] **Voice input (high-value, do if Phase 0 confirmed E2B audio):** mic → native audio transcription → same Ask pipeline. This is the accessibility unlock for a low-literacy user, not polish.
- [ ] Sit with the real farmer, have them run the full loop, capture footage.

**Gate:** region → voice/typed question → grounded answer → log a sale → see the monthly summary → tap a contact, all offline on the phone. You can record the 60s video from this phase alone.

**Cut from this phase:** anything not in the five bullets above. No charts beyond the monthly table, no settings screens, no multi-crop dashboards.

---

## Phase 3 — Feature Ready: Polish, Bonus Quests, Submit (Days 7–8)
**Goal: submission-ready, badges stacked.**

- [ ] Accessibility/visual polish pass (🎨 Off-Brand): contrast, spacing, font scaling, clear loading/error states in the farmer's language.
- [ ] First-run handling: model present check + friendly message; document the offline setup steps so a judge could reproduce the on-device run.
- [ ] 📓 Field Notes write-up: what a ~5B model on a phone can and can't do for a real farmer (honest, specific).
- [ ] README: project name, track, the real farmer + their problem, model + **param count**, honest-fit rationale, how to run on the Space and on a phone, all 4 teammates' HF usernames.
- [ ] **60s demo video — filmed on the phone in airplane mode** (the offline proof is the point), + social post.
- [ ] Final check: Space public under the org, loads cleanly, no keys committed, `.gitignore` excludes the model weights/CSV.

**Badges landed by construction:** 🔌 Off the Grid · 🦙 Llama Champion (GGUF/llama.cpp runtime) · 🎨 Off-Brand · 📓 Field Notes.

**Definition of done:** real farmer recorded using it offline on the phone; Ask + Ledger + Contacts functional on both targets; README complete; video + social post published.

---

## What to Hand the Vibe-Coding LLM

Beyond this plan and the hackathon rules, the LLM needs the things it **cannot invent**. Missing these is the most common way a project like this silently fails.

### 1. Real data you must supply (the LLM cannot make these up)
- **Regional guide corpus** (markdown/JSON) — real agronomic content for *this* crop and region, chunked for RAG.
- **Crop calendar** for the region (sowing/harvest/spray windows) as a small CSV.
- **Verified agri-officer contacts** — real names + numbers. Safety-critical; never model-generated.

### 2. The farmer profile
State/district · exact crop(s) · **language + script** · literacy level and whether voice-first · **phone model + RAM** (Pixel 10, 12 vs 16GB) · 5–10 of their actual real questions, verbatim.

### 3. Feature specs with few-shot examples
- **Ledger schema** + 8–10 example sentences *in the farmer's language* → the exact JSON you expect. This is what makes extraction reliable.
- **Ask** examples: a few Question → grounded-Answer pairs, and an explicit list of question types that must route to contacts instead of being answered.

### 4. Runtime / environment spec
- Python version, `gradio` version, the `generate()` backend interface (signature + both implementations), Space hardware tier.
- Termux + Ollama setup steps for the phone; the model identifier (`gemma4:e2b`) and launch flags (`think=False`, MTP off).
- Env var contract: `BACKEND=llama_cpp | ollama`.

### 5. UI constraints
Target viewport = phone. Minimum font/button sizes, contrast target, the language's font file, and the on-screen copy (button labels, errors, empty states) written in the farmer's language.

### 6. Guardrails / decision log (paste as standing rules)
≤32B, document params · Gradio only · must run fully offline · no cloud APIs · safety questions → contacts, not the model · don't add features outside the four must-builds without flagging.

### 7. Acceptance tests per feature
One concrete pass/fail check each (e.g., "given `'sold 40kg tomatoes 1200 rupees today'` the ledger row is `{qty:40, item:tomatoes, price:1200, date:today}`"), so the LLM can self-verify instead of guessing when it's done.