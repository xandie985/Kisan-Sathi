import os
import time
import requests
import json

# Backend configuration via environment variable. Defaults to auto-detected or "mock"
try:
    import llama_cpp
    default_backend = "llama_cpp"
except ImportError:
    default_backend = "mock"
BACKEND = os.environ.get("BACKEND", default_backend).lower()

# Constants for Hugging Face Space model loading
MODEL_REPO = "bartowski/google_gemma-4-E2B-it-GGUF"
MODEL_FILE = "google_gemma-4-E2B-it-Q4_K_M.gguf"
LOCAL_MODEL_DIR = os.environ.get("MODEL_DIR", "./model")

_llama_model = None

def _download_gguf():
    """Download GGUF model from Hugging Face if not already present."""
    os.makedirs(LOCAL_MODEL_DIR, exist_ok=True)
    local_path = os.path.join(LOCAL_MODEL_DIR, MODEL_FILE)
    if os.path.exists(local_path):
        print(f"[llm.py] Model GGUF already exists at {local_path}")
        return local_path

    print(f"[llm.py] Downloading {MODEL_FILE} from HF repo {MODEL_REPO}...")
    try:
        from huggingface_hub import hf_hub_download
        downloaded_path = hf_hub_download(
            repo_id=MODEL_REPO,
            filename=MODEL_FILE,
            local_dir=LOCAL_MODEL_DIR,
            local_dir_use_symlinks=False
        )
        print(f"[llm.py] Model downloaded successfully to {downloaded_path}")
        return downloaded_path
    except Exception as e:
        print(f"[llm.py] Error downloading model from Hugging Face: {e}")
        # Return none or fallback
        return None

def init_llama_cpp():
    """Lazy initialization of llama_cpp model."""
    global _llama_model
    if _llama_model is not None:
        return _llama_model

    try:
        from llama_cpp import Llama
    except ImportError:
        print("[llm.py] Warning: llama-cpp-python is not installed. Falling back to mock backend.")
        return None

    model_path = _download_gguf()
    if not model_path or not os.path.exists(model_path):
        print("[llm.py] Error: Model file not found. Cannot load llama_cpp.")
        return None

    print(f"[llm.py] Loading model into memory: {model_path}")
    # On Hugging Face Spaces, default to 1 thread to prevent scheduling/repacking crashes.
    num_threads = 1 if os.environ.get("SPACE_ID") else 4
    try:
        # Load model with reasonable context and threads. Disable speculative decoding/MTP.
        _llama_model = Llama(
            model_path=model_path,
            n_ctx=2048,
            n_threads=num_threads,
            verbose=False
        )
        print("[llm.py] llama_cpp model loaded successfully!")
        return _llama_model
    except Exception as e:
        print(f"[llm.py] Error loading llama_cpp: {e}")
        return None

def generate_mock(prompt, system=""):
    """Simulate streaming for the mock backend."""
    prompt_lower = prompt.lower()
    
    # Simple rule-based mock responses for testing Hindi and English crop/ledger flows
    if "पीलापन" in prompt_lower or "yellow" in prompt_lower:
        response = (
            "गेहूं में पीलापन (Yellowing of wheat leaves) नाइट्रोजन की कमी या अधिक सिंचाई के कारण हो सकता है।\n\n"
            "**सलाह:**\n"
            "1. सिंचाई कम करें और मिट्टी में नमी की जांच करें।\n"
            "2. यूरिया (Nitrogen fertilizer) का छिड़काव करें (लगभग 20-25 किलोग्राम प्रति एकड़)।\n"
            "3. यदि समस्या बनी रहती है, तो 0.5% फेरस सल्फेट का छिड़काव करें।"
        )
    elif "झुलसा" in prompt_lower or "blight" in prompt_lower:
        response = (
            "आलू में झुलसा रोग (Blight disease) कवक (fungus) के कारण होता है। यह दो प्रकार का होता है: अगेती और पिछेती झुलसा।\n\n"
            "**सलाह:**\n"
            "1. मैन्कोजेब (Mancozeb) या कॉपर ऑक्सीक्लोराइड का 2 ग्राम प्रति लीटर पानी में मिलाकर छिड़काव करें।\n"
            "2. संक्रमित पौधों की पत्तियों को खेत से निकाल दें ताकि यह अन्य पौधों में न फैले।\n"
            "3. रात में अधिक नमी होने पर विशेष ध्यान रखें।"
        )
    elif "सिंचाई" in prompt_lower or "irrigate" in prompt_lower or "water" in prompt_lower:
        response = (
            "गेहूं में सिंचाई की मुख्य 6 अवस्थाएं होती हैं:\n"
            "1. **ताज जड़ विकास (CRI)**: बुवाई के 21-25 दिन बाद (सबसे महत्वपूर्ण)।\n"
            "2. **कल्ले फूटते समय (Tillering)**: बुवाई के 40-45 दिन बाद।\n"
            "3. **गांठ बनते समय (Late Jointing)**: बुवाई के 60-65 दिन बाद।\n"
            "4. **फूल आने पर (Flowering)**: बुवाई के 80-85 दिन बाद।\n"
            "5. **दूधिया अवस्था (Milking)**: बुवाई के 100-105 दिन बाद।\n"
            "6. **दाना पकते समय (Dough)**: बुवाई के 115-120 दिन बाद।"
        )
    elif "ledger" in prompt_lower or "बहीखाता" in prompt_lower or "बेचा" in prompt_lower or "खरीदा" in prompt_lower or "sold" in prompt_lower or "bought" in prompt_lower:
        # Mock structured extraction JSON for the ledger
        if "गेहूं" in prompt_lower or "wheat" in prompt_lower:
            item = "Wheat (गेहूं)"
            qty = "40 kg"
            price = "1200"
        elif "आलू" in prompt_lower or "potato" in prompt_lower:
            item = "Potato (आलू)"
            qty = "500 kg"
            price = "6000"
        else:
            item = "Crop (फसल)"
            qty = "100 kg"
            price = "2000"
            
        data = {
            "date": "Today",
            "item": item,
            "qty": qty,
            "price": price,
            "type": "sale" if ("बेचा" in prompt_lower or "sold" in prompt_lower) else "purchase"
        }
        response = f"JSON_OUTPUT: {json.dumps(data)}"
    else:
        response = (
            "नमस्ते! मैं आपका किसान साथी हूँ। मैं आपको फसल प्रबंधन, सिंचाई, और बहीखाता (ledger) में मदद कर सकता हूँ।\n"
            "आप मुझसे गेहूं या आलू की खेती के बारे में सवाल पूछ सकते हैं, या कोई बिक्री दर्ज करने के लिए कह सकते हैं।"
        )
        
    # Yield word-by-word with delay to simulate streaming
    accumulated = ""
    for word in response.split(" "):
        accumulated += word + " "
        yield accumulated
        time.sleep(0.04)

def generate_ollama(prompt, system=""):
    """Query the local Ollama server running Gemma 4 E2B."""
    url = "http://localhost:11434/api/generate"
    headers = {"Content-Type": "application/json"}
    
    # We construct the prompt, embedding the system instruction if present
    full_prompt = f"{system}\n\nUser: {prompt}\nAssistant:" if system else prompt
    
    payload = {
        "model": "gemma4:e2b",
        "prompt": full_prompt,
        "stream": True,
        "options": {
            "think": False, # Enforce thinking off for speed
            "temperature": 0.3,
            "top_p": 0.9
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, stream=True, timeout=10)
        if response.status_code != 200:
            yield f"Error: Ollama returned status code {response.status_code}. Make sure Ollama is serving the model."
            return
            
        accumulated = ""
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line.decode('utf-8'))
                text = chunk.get("response", "")
                accumulated += text
                yield accumulated
    except requests.exceptions.ConnectionError:
        yield "Error: Could not connect to local Ollama on http://localhost:11434. Make sure 'ollama serve' is running in Termux/on your computer."
    except Exception as e:
        yield f"Error calling Ollama backend: {e}"

def generate_llama_cpp(prompt, system=""):
    """Query the in-process llama-cpp-python model."""
    model = init_llama_cpp()
    if model is None:
        # Fallback to mock if loading fails
        print("[llm.py] Fallback to mock backend due to loading error.")
        for chunk in generate_mock(prompt, system):
            yield chunk
        return

    # Gemma 4 Chat template style
    formatted_prompt = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
    
    try:
        response = model(
            formatted_prompt,
            max_tokens=512,
            temperature=0.3,
            top_p=0.9,
            stream=True
        )
        
        accumulated = ""
        for chunk in response:
            text = chunk['choices'][0]['text']
            accumulated += text
            yield accumulated
    except Exception as e:
        yield f"Error running in-process llama.cpp: {e}"

def generate(prompt, system="", stream=True):
    """Entry point for LLM text generation."""
    print(f"[llm.py] Using backend: {BACKEND}")
    if BACKEND == "ollama":
        generator = generate_ollama(prompt, system)
    elif BACKEND == "llama_cpp":
        generator = generate_llama_cpp(prompt, system)
    else: # mock
        generator = generate_mock(prompt, system)
        
    if stream:
        return generator
    else:
        # Consume generator for non-streaming output
        res = ""
        for chunk in generator:
            res = chunk
        return res
