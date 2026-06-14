---
title: Kisan-Sathi
emoji: 🚜
colorFrom: green
colorTo: yellow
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
- **Verification Plan:** Ramesh can open Kisan-Sathi in his mobile web browser connected to a local Termux server on his phone, turn on airplane mode, and successfully ask crop questions, consult his crop calendar, and register sales in his digital ledger.

---

## 🔌 Off the Grid: Technical Stack & Model Choice

- **Primary Model:** `Gemma 4 E2B` (Effective parameters: **2.3B**, total size: **5.1B** parameters).
- **Quantization:** `Q4_K_M GGUF` (approx. 2.9 GB RAM footprint, running comfortably on Pixel 10).
- **Runtime Abstraction (`src/llm.py`):**
  - **In-Process Inference:** Powered by `llama-cpp-python` loading the Gemma 4 E2B GGUF file directly in Python.
  - **Dev/Mock Mode:** Lightweight keyword and regex-based response simulator to facilitate fast UI/UX iterations without loading weights.

---

## 🛠️ Key Features

1. **💬 Ask Sathi (कृषि सलाहकार):** Dual-language (Hindi/English) chatbot grounded in local agricultural guides for Kanpur Dehat, UP.
2. **📓 Digital Ledger (डिजिटल बहीखाता):** Natural language parsing of expenses and sales, extracting structured entries to a local SQLite database (`kisan.db`) and displaying real-time monthly summaries (Total Income, Total Expense, Net Balance). Supports individual row deletion, ledger clearing, and CSV export.
3. **📅 Personalized Crop Calendar (फसल कैलेंडर):** Dynamic timelines generated from templates using the crop sowing date. Allows adding multiple calendars, tracking checkable tasks, highlighting the next action in the nudge banner, and deleting calendars.
4. **📞 Local Emergency Directory (स्थानीय संपर्क):** A list of verified local agricultural officers and scientists. 
   - *Safety Guardrail:* Questions containing high-risk keywords (e.g., suicide, pesticide poisoning, severe debt) bypass the LLM entirely and immediately present direct-dial emergency cards to prevent hallucinations during crises.
   - *First-run Bootstrap Search:* Upon first initialization, the app performs a web search for local Kanpur Dehat agricultural phone listings, merges them with verified seed numbers, and saves the file locally for future offline reference.

### 🌟 Recent Developments & Enhancements

- **SQLite Database Persistence**: Migrated local storage from JSON/CSV files to a native SQLite database (`kisan.db`), ensuring reliable offline persistence on phone and Termux.
- **Personalized Crop Calendar**: Created a dynamic crop timeline generated deterministically from sowing dates, complete with checkable task status checkboxes, active calendars table view, next-action highlight, and delete calendar operations.
- **Ledger Enhancement & CSV Export**: Added capability to delete individual transactions, clear the entire ledger, and export records as a standard CSV format.
- **Removed Ollama Integration**: Cleaned up the codebase to focus exclusively on in-process `llama.cpp` and simulated `mock` modes, avoiding local server setup friction.
- **Backend Migration to FastAPI**: Switched from the deprecated `gr.Server` to a standard FastAPI application, serving a custom glassmorphism single‑page app at the root path (`/`) and mounting a Gradio `ChatInterface` fallback at `/gradio` for compatibility.
- **Graceful Llama.cpp Fallback**: Added robust error handling to detect Windows AVX‑512 instruction errors (`0xc000001d`) and automatically fall back to a mock backend, ensuring the app remains operational on diverse hardware.
- **Sequential Dialogue Memory (Session History)**: Implemented full conversational history tracking. Sequential chat turns are dynamically preserved and forwarded to edge backends (`llama.cpp`) so the assistant retains context across dialogue exchanges.
- **Zero-Dependency Markdown Parsing**: Embedded a lightweight regex‑based client‑side parser to cleanly transform headers, bolding (`**`), italics, and bulleted/numbered lists into native HTML elements during stream rendering, preventing raw Markdown chars from cluttering the chat view.
- **Multilingual Support & Hinglish Option**: Extended language support with a fully translated **Hinglish** localization. The model uses Romanized Hindi (e.g., "Namaste Sandeep ji!…") when Hinglish is selected, matching both UI text, quick preset chips, and downstream RAG guide configurations.
- **Short, Crisp, & Precise Prompt Constraints**: Optimized prompt guidelines to strictly enforce brief responses (max 120‑150 words / 3‑4 bullet points) to prevent the edge LLM text generation from hitting length cut‑offs or outputting verbose paragraphs.
- **Name & State Consistency**: Re‑routed startup initialization hooks to fetch actual onboarding values (e.g., *Sandeep*) dynamically from storage rather than displaying placeholder stubs like *Ramesh*, ensuring UI elements are personalized.
- **Gemma 4 Repetition Loop Fix**: Resolved prefix repeating token loops in GGUF stream generation by tweaking in‑process generation delta loops to yield delta tokens cleanly.
- **Hinglish Safety Stem‑Matching**: Upgraded keyword detection to use stem matching (e.g., matching "suicid") so Hinglish variants like "suicidal feel ho raha hai" are intercepted properly and routed to mental health crisis lines.
- **Real Offline ASR via whisper.cpp**: Replaced mock audio transcription with real speech‑to‑text using `pywhispercpp` (C/C++ bindings for OpenAI Whisper). Uses the multilingual `tiny` model (~75 MB GGUF) for Hindi/English voice input transcription. Falls back to mock ASR gracefully when `pywhispercpp` is not installed.
- **Client‑Side WAV Transcoding via Web Audio API**: Fixed browser incompatibilities where `MediaRecorder` saved audio as WebM/OGG container formats. Added an async converter that decodes raw audio chunks, resamples to 16 kHz mono, and encodes to standard 16‑bit PCM WAV before upload.
- **Async Response Streaming Loop Fix**: Wrapped the event generator loop in `app.py` with `await asyncio.sleep(0.01)` to yield control back to the ASGI server’s asyncio loop, ensuring each chunk is flushed to the browser immediately.
- **Special Token Filtering**: Added automated regex-based filtering (`re.sub(r'\|?<\|im_(?:end|start)\|>', '', chunk)`) to cleanly strip out chat template boundary tokens (like `<|im_start|>` and `<|im_end|>`) from the generation output stream before browser delivery.
- **Ledger Key Mapping Normalization**: Resolved UI table crash when rendering Digital Ledger transactions by normalizing column key schemas and mapping variable types to clear "Sale" and "Purchase" entries.
- **Fully Localized Seasonal Nudges**: Corrected mixed‑language representations inside the seasonal nudge banner, ensuring full translation based on selected locales (Hindi, English, Hinglish) and fixing double light‑bulb emoji rendering.
- **Removed Vision & Image Support**: Fully deprecated and removed all vision/image processing inputs, routes, model layers, and camera upload triggers from both backend generators and frontend UI, focusing the assistant on text and speech‑to‑text operations.
- **Latency & Timeout Fallbacks for local GGUF (`src/llm.py`)**: To prevent the application from hanging on "Thinking..." when running local inference on slower CPU architectures (e.g. without AVX-512) or shared containers (like Hugging Face Spaces free-tier CPUs), the initialization timeout and prompt prefill timeout thresholds were increased to **120s**. If model loading or initial prompt evaluation exceeds 120 seconds, `llama_cpp` is disabled for subsequent prompts, falling back to the mock backend.
- **Thread-Safety Lock to Prevent KV Cache Corruption (`src/llm.py`)**: Implemented a global `threading.Lock` inside `generate_llama_cpp()` to serialize access to the local GGUF model. This prevents concurrent calls from corrupting the model's KV cache and causing token generation loops or garbled text.
- **Digital Ledger Parser Fallback (`src/llm.py` & `src/ledger.py`)**: Added an intelligent regex-based parser to the simulated mock backend `generate_mock` to intercept structured extraction requests (checking for `"precise data extractor"` or `"json format"` system prompts) and parse fields like item, quantity, price, and type, returning a valid JSON payload when GGUF times out.
- **"Start from Scratch" Reset Feature (`src/db.py`, `app.py`, `assets/index.html`)**: Added a global reset capability (`db.clear_all_data()`) to clear `profile`, `calendars`, `tasks`, and `ledger` tables and delete local backup files. Exposed a new `@app.post("/api/reset")` endpoint and added a localized **🔄 Reset / सब साफ करें** button to the UI header controls to reset state, clear chat views, and redirect back to onboarding.
- **Mobile Responsive UI CSS (`assets/index.html`)**: Implemented media queries (`@media (max-width: 600px)`) to adapt layouts for mobile views by stacking header controls, adjusting chat message widths to 95%, downsizing font/card metrics, and scaling inputs/buttons for touch layouts.
- **Proactive Nudge Markdown Parser (`assets/index.html`)**: Fixed rendering of raw markdown asterisks (`**`) inside the seasonal nudge banner by routing the API response through the client-side `parseMarkdown()` function.
- **Test Suite Configurations (`scratch/test_server_launch.py`)**: Cleaned up the deprecated `test_server_launch.py` to allow all 6 core component unit tests to pass cleanly.
- **Interactive Multi-Calendar Manager & Aggregated Nudges (`src/db.py`, `app.py`, `assets/index.html`)**: Enabled users to add, view, and manage multiple active crop calendars. The backend aggregates proactive task nudges across all active calendars based on current system date comparison to keep the farmer fully informed of overlapping schedules.
- **Dynamic Sowing Date Updates & Task Recalculation (`src/db.py`, `app.py`)**: Added a Python backend utility (`db.update_calendar_sow_date()`) to modify sowing dates on existing calendars and dynamically update all associated target dates and action windows based on the crop's schedule template.

---

## 🚀 Setup & Execution Guide

Kisan-Sathi supports three execution modes controlled by the `BACKEND` environment variable: `mock`, `llama_cpp` (in-process GGUF model), and `ollama` (external local API).

---

### Option A: llama.cpp Backend (In-Process GGUF) - Local & HF Spaces
This runs the Gemma 4 model directly inside the Python process using C/C++ bindings. It does not require any background server running.

#### 1. Prerequisites & Installation
Ensure you have activated your virtual environment.

* **Windows / macOS / Linux (Standard CPU-only Wheel)**:
  Download the precompiled binary wheel from the official CPU wheels repository:
  ```powershell
  pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
  ```
  
* **Solving Windows "Illegal Instruction" (0xc000001d / AVX-512 issues)**:
  If you are running a modern CPU (like Intel Core Ultra / Arrow Lake / AMD Ryzen) that does not support AVX-512, the precompiled CPU wheels might crash when matrix operations are executed. You must compile the package from source with AVX-512 disabled.
  
  Make sure you have **Visual Studio Build Tools 2022** (with the *C++ Desktop Development* workload) installed, then run:
  ```powershell
  # 1. Install CMake inside python environment
  pip install cmake
  
  # 2. Recompile llama-cpp-python with AVX-512 and native optimization off
  $env:FORCE_CMAKE="1"
  $env:CMAKE_ARGS="-DGGML_AVX512=OFF -DGGML_NATIVE=OFF"
  pip install llama-cpp-python --force-reinstall --no-cache-dir
  ```

#### 2. Running the App
* **PowerShell**:
  ```powershell
  $env:BACKEND="llama_cpp"
  python app.py
  ```
* **Command Prompt (CMD)**:
  ```cmd
  set BACKEND=llama_cpp
  python app.py
  ```
* **Linux/macOS**:
  ```bash
  export BACKEND=llama_cpp
  python app.py
  ```
*On first launch, the app will automatically download the 2.9 GB Gemma 4 E2B GGUF weights to `./model/`. Subsequent launches are instant and completely offline.*

---

### Option B: Android Mobile Setup (Termux) - Fully Offline
For running the application offline on your Android phone (e.g. Pixel 10), you can compile and run the model natively inside the Python environment in Termux.

#### 1. Prerequisites & Installation
1. **Install Termux**: Download and install Termux from [F-Droid](https://f-droid.org/en/packages/com.termux/) or [GitHub Releases](https://github.com/termux/termux-app/releases).
2. **Upgrade Packages & Install System Toolchain**:
   We must install the C/C++ compiler and CMake inside Termux so that `llama-cpp-python` can be compiled natively for your phone's CPU (optimized automatically for ARM NEON/Vector instructions):
   ```bash
   pkg update && pkg upgrade -y
   pkg install clang python python-pip cmake git make ninja termux-exec binutils tar termux-elf-cleaner -y
   ```
3. **Upgrade Pip & Setup Build Tools**:
   ```bash
   pip install --upgrade pip setuptools wheel
   ```
4. **Compile & Install llama-cpp-python**:
   ```bash
   # Enable compiler optimizations for mobile CPU compilation
   export CFLAGS="-O3"
   pip install --no-cache-dir llama-cpp-python
   ```
5. **Clone Code & Install App Dependencies**:
   ```bash
   git clone https://github.com/xandie985/Kisan-Sathi.git
   cd Kisan-Sathi
   pip install -r requirements.txt
   ```
6. **Launch the App**:
   ```bash
   export BACKEND=llama_cpp
   python app.py
   ```
   *The app will automatically download the Gemma 4 E2B GGUF weights to `./model/` on its first run.*

*You can open your mobile browser to `http://localhost:7860`, turn on **Airplane Mode**, and test the app completely offline.*

---

### Option C: Simulated Mock Backend (For UI/UX Development Only)
To test and develop interface layouts without downloading model weights or compiling binaries:
* **PowerShell**:
  ```powershell
  $env:BACKEND="mock"
  python app.py
  ```
* **Linux/macOS**:
  ```bash
  export BACKEND="mock"
  python app.py
  ```

---

### 📦 Hugging Face Space Deployment Options

#### 1. Docker Space (Recommended)
This repository includes a `Dockerfile` pre-configured to run as a Hugging Face Space.
1. Create a new Space on Hugging Face, select **Docker** as the SDK/Space Type.
2. Push this repository to your Space.
3. The Space build server will automatically:
   - Install the pre-compiled Linux wheels for `llama-cpp-python`.
   - Download the Gemma 4 E2B GGUF weights at build time.
   - Serve the container on port `7860` mapped to `0.0.0.0`.
   - **Payoff**: Instantly loads for the user, zero runtime startup latency, and safe from AVX-512 CPU crashes.

#### 2. Gradio SDK Space (Without Docker)
If you prefer a standard Gradio space:
1. Ensure the `llama-cpp-python` dependency is uncommented in `requirements.txt`.
2. Add the environment variable `BACKEND=llama_cpp` under your Space's Settings page.
3. Push to Hugging Face. The Space will compile `llama-cpp-python` from source on startup and pull model weights on the first query. Note: Compile arguments cannot be modified in this mode, which may lead to AVX-512 `SIGILL` crashes on certain VMs.

#### 3. Hugging Face Space Constraints (CPU Throttling & Thread Count)
* **Issue**: Running multithreaded inference (e.g., `n_threads=4`) on standard 2-vCPU free-tier Hugging Face Spaces can trigger memory/heap corruption (e.g., `malloc(): unsorted double linked list corrupted`) or crash the container during CPU context repacking.
* **Resolution**: The application logic in `src/llm.py` dynamically checks if the app is running in a Hugging Face Space (via `SPACE_ID` environment variable) and limits `n_threads` to `1`. This bypasses resource contention and ensures stable execution at a slight latency cost. If hosting on a paid multi-core GPU/CPU instance, you can safely scale the threads back up.

---

---

## 🛠️ Android (Termux) llama.cpp Troubleshooting Guide

If you attempt **Method 1 (llama.cpp In-Process GGUF)** on Android and encounter build or execution failures, check the solutions below.

### 1. Compiler Error: `unknown argument: '-03'`
* **Problem**: Meson/Clang fails compilation with `cc: error: unknown argument: '-03'`.
* **Cause**: You entered a zero (`-03`) instead of the capital letter `O` (`-O3`) in your optimization flags.
* **Resolution**: Clear the invalid flag and set it correctly:
  ```bash
  unset CFLAGS
  export CFLAGS="-O3"
  ```

### 2. NumPy Compilation Fails (`Preparing metadata did not run successfully`)
* **Problem**: Installing dependencies fails during the build setup for `numpy`.
* **Cause**: Compiling `numpy` from source inside Termux requires complex mathematical compilers.
* **Resolution**: Bypass source-compilation by installing Termux's precompiled `python-numpy` package directly:
  ```bash
  pkg update && pkg install clang python-numpy cmake ndk-sysroot -y
  ```

### 3. Rust/Cargo Compilation Fails (`maturin` or `orjson` errors)
* **Problem**: Build dependencies like `orjson` fail because `maturin` requires a Rust compiler that is missing or fails targets.
* **Cause**: Rust/Cargo is not configured inside the standard Termux shell.
* **Resolution**: Install Rust and pre-compiled libraries from the Termux User Repository (`tur-repo`):
  ```bash
  pkg install tur-repo -y
  pkg install rust libiconv python-pandas python-pillow -y
  ```

### 4. Crash: `RuntimeError: Unsupported platform` on startup
* **Problem**: Starting the app throws `RuntimeError: Unsupported platform` inside `_ctypes_extensions.py`.
* **Cause**: The `llama-cpp-python` python package explicitly blocks Android/Termux environments in its OS-detection logic.
* **Resolution**: Bypass the check by replacing the check with `pass` using this `sed` command:
  ```bash
  sed -i 's/raise RuntimeError("Unsupported platform")/pass/g' /data/data/com.termux/files/usr/lib/python3.13/site-packages/llama_cpp/_ctypes_extensions.py
  ```

### 5. Crash: `FileNotFoundError: Shared library with base name 'llama' not found`
* **Problem**: App fails to load `llama` shared library.
* **Cause**: `llama-cpp-python` expects to find `libllama.so` in `/llama_cpp/libllama.so`, but clang compiles it to `/llama_cpp/lib/libllama.so`.
* **Resolution**: Patch the library loader directly inside the python module using this `sed` command:
  ```bash
  sed -i 's|_lib = load_shared_library(_lib_base_name, _base_path)|_lib = ctypes.CDLL("/data/data/com.termux/files/usr/lib/python3.13/site-packages/llama_cpp/lib/libllama.so")|g' /data/data/com.termux/files/usr/lib/python3.13/site-packages/llama_cpp/llama_cpp.py
  ```

### 6. Panic: `Expect rustls-platform-verifier to be initialized` during download
* **Problem**: The app crashes during GGUF download with a Rust panic from `rustls-platform-verifier`.
* **Cause**: Hugging Face download extensions require Android's Java security layer to verify SSL certificates, which is missing from a standard CLI Termux shell.
* **Resolution**:
  1. Manually download the model using `curl` directly to the correct folder (bypassing the Python downloader):
     ```bash
     mkdir -p ~/Kisan-Sathi/model
     curl -L -o ~/Kisan-Sathi/model/google_gemma-4-E2B-it-Q4_K_M.gguf "https://huggingface.co/bartowski/google_gemma-4-E2B-it-GGUF/resolve/main/google_gemma-4-E2B-it-Q4_K_M.gguf"
     ```
  2. Uninstall the downloader package causing the panic:
     ```bash
     pip uninstall hf-xet -y
     ```

### 7. Dependency Error: `No matching distribution found for wheen`
* **Problem**: During setup, installing dependencies fails with: `ERROR: Could not find a version that satisfies the requirement wheen`.
* **Cause**: Typo in the command (`wheen` instead of `wheel`).
* **Resolution**: Run the corrected command:
  ```bash
  pip install --upgrade pip setuptools wheel
  ```

### 8. App Retries Downloading Model (or Model Folder Mismatch)
* **Problem**: The manual `curl` download succeeded, but running the app still triggers the Hugging Face download process (which crashes with the `rustls` verifier panic).
* **Cause**: The model file `google_gemma-4-E2B-it-Q4_K_M.gguf` is in the wrong directory (e.g. root of `Kisan-Sathi` or in `snapshots/` folder but not inside the expected `./model/` folder).
* **Resolution**: Ensure the model is located exactly inside the `model/` directory of the application:
  ```bash
  mkdir -p ~/Kisan-Sathi/model
  mv ~/Kisan-Sathi/google_gemma-4-E2B-it-Q4_K_M.gguf ~/Kisan-Sathi/model/
  ```

### 9. Error: `Failed to load model from file: ./model/google_gemma-4-E2B-it-Q4_K_M.gguf`
* **Problem**: The app outputs `[llm.py] Error loading llama_cpp: Failed to load model from file` and falls back to mock mode.
* **Cause**: 
  1. The GGUF file is corrupted/incomplete because the download was interrupted.
  2. The mobile device ran out of RAM (Out of Memory) attempting to load the 3.46 GB model.
* **Resolution**:
  * **Check File Integrity**: Run `ls -lh ~/Kisan-Sathi/model/google_gemma-4-E2B-it-Q4_K_M.gguf`. The size must be around `3.5G` (approx. 3,460,000,000 bytes). If it is smaller, delete it and download again using `curl` with the `-L` option.
  * **Reduce RAM Footprint**: Open `src/llm.py` and modify the `Llama(...)` constructor parameters to lower memory usage. Reduce context window `n_ctx` (e.g., set to `512` or `1024`) and limit CPU threads:
    ```python
    _llama_model = Llama(
        model_path=model_path,
        n_ctx=512,        # Reduces context memory footprint
        n_threads=4,      # Matches standard mobile core counts
        verbose=False
    )
    ```

---

## 👥 Team Members (HF Usernames)
- `@skushwaha` (Lead Developer)
- `@teammate2` (Agri-RAG Integrator)
- `@teammate3` (Edge Optimizer)
- `@teammate4` (User Research & Testing)
