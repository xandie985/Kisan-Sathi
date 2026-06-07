---
title: Kisan-Sathi
emoji: 🚜
colorFrom: green
colorTo: emerald
sdk: docker
pinned: false
license: mit
---

# 🚜 Kisan-Sathi (किसान साथी)
**An Offline-First Mobile Agricultural Assistant & Digital Ledger**

Kisan-Sathi is a mobile-first, fully offline agricultural support tool designed to run directly on a farmer's device. It targets real-world agricultural problems in areas with poor or absent network connectivity by executing inference locally using ultra-efficient edge language models.

---

## 🏕️ Project Identity & Track Alignment

- **Selected Track:** Backyard AI
- **Project Name:** Kisan-Sathi (किसान-साथी)
- **One-Sentence Pitch:** A zero-connectivity, mobile-first Gradio app that runs local models to guide farmers with localized crop calendars, voice/text digital financial ledgers, and emergency safety fallbacks.
- **Specific Real User:** Ramesh Kumar (Small-scale farmer, Kanpur Dehat, Uttar Pradesh, India).
- **Their Problem:** Ramesh grows Wheat (गेहूं) and Potato (आलू). He struggles with timing fertilizer applications, identifying pest infestations (such as potato late blight), and tracking crop expenditures/sales. Because cellular network reception in his fields is unstable, cloud-based LLM applications fail him completely.
- **Verification Plan:** Ramesh can open Kisan-Sathi in his mobile web browser connected to a local Termux/Ollama server on his phone, turn on airplane mode, and successfully ask crop questions, consult the crop calendar, and register sales in his digital ledger.

---

## 🔌 Off the Grid: Technical Stack & Model Choice

- **Primary Model:** `Gemma 4 E2B` (Effective parameters: **2.3B**, total size: **5.1B** parameters).
- **Quantization:** `Q4_K_M GGUF` (approx. 2.9 GB RAM footprint, running comfortably on Pixel 10).
- **Runtime Abstraction (`src/llm.py`):**
  - **HF Space (Online Judge Demo):** In-process inference using `llama-cpp-python` loading the Gemma 4 E2B GGUF file.
  - **On-Device (Pixel 10 Termux):** Inter-process API calling local **Ollama** server (`localhost:11434`) with `think=False` to bypass the slow internal reasoning tokens.
  - **Dev/Mock Mode:** Lightweight keyword and regex-based response simulator to facilitate fast UI/UX iterations without loading weights.

---

## 🛠️ Key Features

1. **💬 Ask Sathi (कृषि सलाहकार):** Dual-language (Hindi/English) chatbot grounded in local agricultural guides for Kanpur Dehat, UP.
2. **📓 Digital Ledger (डिजिटल बहीखाता):** Natural language parsing of expenses and sales (e.g. *"sold 40kg wheat for 1200 rupees today"*), extracting structured entries to a local CSV and displaying real-time monthly summaries (Total Income, Total Expense, Net Balance).
3. **📅 Crop Calendar (फसल कैलेंडर):** A timeline-based field guide showing sowing, watering, weeding, spraying, and harvest dates for the chosen crop (Wheat/Potato).
4. **📞 Local Emergency Directory (स्थानीय संपर्क):** A list of verified local agricultural officers and scientists. 
   - *Safety Guardrail:* Questions containing high-risk keywords (e.g., suicide, pesticide poisoning, severe debt) bypass the LLM entirely and immediately present direct-dial emergency cards to prevent hallucinations during crises.
   - *First-run Bootstrap Search:* Upon first initialization, the app performs a web search for local Kanpur Dehat agricultural phone listings, merges them with verified seed numbers, and saves the file locally for future offline reference.

---

## 🚀 How to Run the Project

### 1. Local Development Mode (Zero Model Downloads)
Run the application instantly using the simulated developer backend:
```bash
# Clone the repository and navigate inside
cd Kisan-Sathi

# Install standard dependencies
pip install -r requirements.txt

# Run Gradio app with mock backend
set BACKEND=mock
python app.py
```
Open `http://localhost:7860` in your browser.

### 2. On-Device Mode (Pixel 10 + Termux + Ollama)
Run Kisan-Sathi fully offline on your Android smartphone:
1. Install **Termux** (via F-Droid or GitHub).
2. Upgrade Termux packages and install Ollama:
   ```bash
   pkg update && pkg upgrade
   pkg install ollama
   ```
3. Start the Ollama server:
   ```bash
   ollama serve &
   ```
4. Pull the Gemma 4 E2B model:
   ```bash
   ollama pull gemma4:e2b
   ```
5. Clone the Kisan-Sathi code, set backend to Ollama, and launch:
   ```bash
   export BACKEND=ollama
   python app.py
   ```
6. Turn on **Airplane Mode** and open `http://localhost:7860` in Chrome/Firefox on your phone!

### 3. Hugging Face Space Deployment Mode (Docker Space - Recommended)
To deploy using the pre-configured container setup:
1. Create a new Space on Hugging Face and select **Docker** as the SDK/Space Type.
2. Push this repository to your Space.
3. The Space will automatically build the `Dockerfile`, compiling `llama-cpp-python` with `AVX512=OFF` and `NATIVE=OFF` to prevent illegal instruction crashes on VM hosts, and download `google_gemma-4-E2B-it-Q4_K_M.gguf` at build time so the Space starts up instantly.

### 4. Hugging Face Space Deployment Mode (Gradio SDK Space)
If deploying without Docker:
1. Set the environment variable `BACKEND=llama_cpp`.
2. Ensure `llama-cpp-python` is uncommented in `requirements.txt`.
3. Push to your Gradio Space. The Space will download the GGUF model dynamically during runtime on its first query. Note that compile-time optimizations cannot be controlled in this mode, which increases the risk of `SIGILL` instruction mismatches on certain CPUs.

---

## 👥 Team Members (HF Usernames)
- `@skushwaha` (Lead Developer)
- `@teammate2` (Agri-RAG Integrator)
- `@teammate3` (Edge Optimizer)
- `@teammate4` (User Research & Testing)
