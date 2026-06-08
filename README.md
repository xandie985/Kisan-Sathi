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

### Option B: Ollama Backend (API Client) - Windows / macOS / Linux
This configuration runs Ollama as an external service on your system, and the Python app behaves as a lightweight API client.

#### 1. Prerequisites & Installation
1. Download and run the official [Ollama Installer](https://ollama.com/).
2. Pull the Gemma 4 E2B model in your terminal:
   ```bash
   ollama pull gemma4:e2b
   ```
3. Ensure the Ollama background service is running (usually does so automatically).

#### 2. Running the App
1. Run the application with the `ollama` backend:
   * **PowerShell**:
     ```powershell
     $env:BACKEND="ollama"
     python app.py
     ```
   * **Linux / macOS**:
     ```bash
     export BACKEND="ollama"
     python app.py
     ```

---

### Option C: Android Mobile Setup (Termux) - Fully Offline
For running the application offline on your Android phone (e.g. Pixel 10), we support two methods. Method 1 (`llama.cpp`) runs the model in-process and is preferred; Method 2 (`Ollama`) acts as a local API client and serves as a fallback.

#### Method 1: llama.cpp Backend (In-Process GGUF) - PREFERRED
This compiles and runs the model natively inside the Python environment in Termux.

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

#### Method 2: Ollama Backend (Local Client) - FALLBACK
If Method 1 fails due to NDK compilation constraints on your device, you can use the pre-compiled Ollama server as a fallback.

1. **Install System Dependencies**:
   ```bash
   pkg update && pkg upgrade -y
   pkg install ollama python git -y
   ```
2. **Start the Ollama daemon**:
   ```bash
   ollama serve &
   ```
3. **Download the Gemma 4 E2B model**:
   ```bash
   ollama pull gemma4:e2b
   ```
4. **Clone Code & Install App Dependencies**:
   ```bash
   git clone https://github.com/xandie985/Kisan-Sathi.git
   cd Kisan-Sathi
   pip install -r requirements.txt
   ```
5. **Launch the App**:
   ```bash
   export BACKEND=ollama
   python app.py
   ```

*For both Android methods, you can open your mobile browser to `http://localhost:7860`, turn on **Airplane Mode**, and test the app completely offline.*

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

---

## 👥 Team Members (HF Usernames)
- `@skushwaha` (Lead Developer)
- `@teammate2` (Agri-RAG Integrator)
- `@teammate3` (Edge Optimizer)
- `@teammate4` (User Research & Testing)
