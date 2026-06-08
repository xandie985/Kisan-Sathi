# Kisan-Sathi — Enhancement Backlog (Hackathon Points)

**Sequencing rule:** anything that should appear in the demo video must ship *before* you film Ramesh. Everything else (Field Notes, eval write-up, fine-tune) can come after, because the video isn't blocked on it.

```
BEFORE filming:  Voice → Onboarding → UI polish (gr.Server) → RAG citations → Crisis guardrail (Hindi) → Weekly nudge
THE PIVOT:       Record Ramesh using it offline (airplane mode)   ← the Backyard AI criterion
AFTER filming:   Field Notes post → Honest eval → Fine-tune (gated)
```

---

## P0 — Do these; they win the track

### 1. Demo video of Ramesh using it offline *(my addition — highest ROI)*
"The person actually used it" is the Backyard AI judging line. This footage is the submission.
- [ ] Film Ramesh in his own context (field/home), in Hindi, **by voice**, with the phone in **airplane mode** (the offline proof must be on camera).
- [ ] Capture the full loop in one take: ask a pest question → grounded answer (show the source snippet) → log a real sale by voice → monthly summary updates → tap an agri-officer contact.
- [ ] Get his face + hands on the device. 60s, minimal narration, his language with subtitles.
- **Serves:** Backyard AI "actually used it" + honest fit + Off the Grid (visibly).

### 2. Fix the contact bootstrap + harden the crisis guardrail *(my flag)*
- [ ] Remove the automatic first-run web search; ship a **verified offline contact bundle** instead. If you want refresh, make it manual + optional + online-only, and never let it touch the crisis seed numbers.
- [ ] Add **Hindi** high-risk detection (not just English) for the LLM-bypass.
- [ ] Crisis cards carry verified, offline numbers: Kisan Call Centre (agronomy) + a national mental-health line (e.g. Tele-MANAS) for distress. **Confirm current numbers before shipping.**
- **Serves:** protects Off the Grid; responsible-AI strength for a vulnerable user (a real judging positive).

---

## P1 — High value, low/medium cost

### 3. Voice input via on-device ASR *(your #2, de-risked)*
Do **not** use Gemma's native audio (llama.cpp multimodal audio is experimental and unavailable on Ollama) or browser Web Speech (cloud → breaks offline).
- [ ] Add `whisper.cpp` (tiny/base, Hindi) compiled in Termux + on the Space; or `faster-whisper` on the Space.
- [ ] `gr.Audio(sources=["microphone"])` → transcribe → feed text into the existing Ask/Ledger pipelines.
- [ ] Test Hindi transcription accuracy on Ramesh's real phrasing during Phase-0-style spike before wiring it everywhere.
- **Serves:** accessibility for a low-literacy user = the single biggest real-use win + honest fit.

### 4. Off-Brand custom frontend via `gr.Server` *(your #1)*
Confirmed API: `gradio.Server` is a FastAPI server with Gradio's engine (queuing, SSE streaming, Spaces support). Lets you serve your own mobile-first HTML/JS while keeping the Python backend.
- [ ] Move inference behind `@app.api(name="generate", stream_every=0.5)` streaming endpoints; serve a custom HTML page from `@app.get("/")`.
- [ ] Design for the farmer, not for flash: large tap targets, icon-driven tabs, Hindi-first labels, a prominent mic button, high contrast, big fonts. The "custom UI" should *earn its keep as accessibility*, which also satisfies Off-Brand.
- [ ] Keep it working on both targets (Docker Space + Termux on :7860).
- **Serves:** 🎨 Off-Brand + Gradio-polish criterion + honest fit (UI serves the real user).

### 5. First-run onboarding *(your #3, scoped)*
- [ ] One-time first-run screen: **name + State + District** (India-scoped; default to Ramesh's, editable). Skip a global country/city picker — Backyard rewards specific, not general.
- [ ] Persist to local JSON; greet by name in Hindi; use the location to select the active offline bundle (guides + calendar + contacts).
- **Serves:** personalization for the demo + shows the design localizes cleanly.

### 6. Make RAG grounding visible *(my addition)*
- [ ] Show the retrieved guide snippet/source under each answer ("स्रोत: …").
- **Serves:** trust + proves the RAG is real, not vibes; strong on-camera credibility beat.

### 7. Field Notes blog post *(my addition — cheap quest)*
- [ ] Turn your existing 9-issue Termux troubleshooting log into a post: "Running a multimodal LLM fully offline on a Pixel 10 — what actually breaks (and the fixes)."
- **Serves:** 📓 Field Notes. Content already exists; near-zero marginal cost.

---

## P2 — Stretch / nice-to-have

### 8. "This week on your farm" nudge *(my addition)*
- [ ] On open: crop + current date + calendar → one proactive line ("आलू: इस हफ़्ते झुलसा रोग का ख़तरा — निचली पत्तियाँ जाँचें").
- **Serves:** delight + makes the app proactive, not just reactive. Small, good demo moment.

### 9. Honest eval *(my addition; also the fine-tune baseline)*
- [ ] 20–30 real Ramesh-type questions (Hindi/English) → run offline → mark correct/useful in a small table.
- **Serves:** evidence for honest fit; feeds Field Notes; baseline to prove any fine-tune actually helped.

### 10. Image input — leaf photo *(your #2b; responsible framing)*
Requires the llama.cpp multimodal path (`mmproj` projector + `llama-server`/`llama-mtmd-cli` or the multimodal chat handler in `llama-cpp-python`) — **not Ollama** — plus extra RAM. A 2.3B model must not give authoritative diagnoses.
- [ ] Only after P0/P1 are done. `gr.Image` → "describe what's visible + general guidance + **route to the agri-officer to confirm**." Never a definitive diagnosis.
- **Serves:** addresses Ramesh's pest-ID problem partially; risk is accuracy + memory, hence P2.

### 11. Fine-tune on agriculture data *(your #4 — highest cost/risk; gate it)*
**Go/no-go gate: only attempt after the demo video is recorded.** A fine-tune that isn't validated to help is worse than none, and Well-Tuned requires publishing the weights.
- [ ] Source a focused Hindi/English agriculture instruction set (India-relevant).
- [ ] LoRA/QLoRA via Unsloth (supports Gemma 4 E2B + GGUF export) → **evaluate on the held-out set from #9** → only keep if it beats base → merge → re-quantize to Q4_K_M → **re-test on the phone**.
- [ ] Publish base + LoRA + the eval table on HF.
- **Serves:** 🎯 Well-Tuned. Only worth it if the eval shows real improvement and time remains.

---

## Quest scorecard after this backlog
🔌 Off the Grid ✓ · 🦙 Llama Champion ✓ · 🎨 Off-Brand (#4) · 📓 Field Notes (#7) · 🎯 Well-Tuned (#11, if it pans out). Backyard AI core: specific real user ✓, *actually used it* (#1), honest fit ✓✓.