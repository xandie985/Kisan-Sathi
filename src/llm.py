import os
import time
import requests
import json
import base64
from PIL import Image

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
    num_threads = 1 if os.environ.get("SPACE_ID") else 4
    try:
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

def downscale_image(image_path, max_dim=512):
    """
    Downscales the image if any dimension exceeds max_dim to save compute.
    Saves the downscaled image to a temporary file and returns its path.
    """
    if not image_path or not os.path.exists(image_path):
        return image_path
        
    try:
        img = Image.open(image_path)
        width, height = img.size
        if width > max_dim or height > max_dim:
            if width > height:
                new_width = max_dim
                new_height = int(height * (max_dim / width))
            else:
                new_height = max_dim
                new_width = int(width * (max_dim / height))
            
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            dir_name = os.path.dirname(image_path)
            base_name = "downscaled_" + os.path.basename(image_path)
            temp_path = os.path.join(dir_name, base_name)
            img.save(temp_path, quality=85)
            print(f"[llm.py] Downscaled image from {width}x{height} to {new_width}x{new_height}")
            return temp_path
    except Exception as e:
        print(f"[llm.py] Error downscaling image: {e}")
    return image_path

def encode_image_to_base64(image_path):
    """Encodes image file to base64 string."""
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        print(f"[llm.py] Error encoding image: {e}")
        return None

def mock_transcribe_audio(audio_path, prompt=""):
    """Simulates ASR (speech-to-text) offline transcription for the demo."""
    prompt_lower = str(prompt).lower() if prompt else ""
    if "potato" in prompt_lower or "आलू" in prompt_lower:
        return "आलू में झुलसा रोग (blight) से कैसे बचाएं?"
    elif "wheat" in prompt_lower or "गेहूं" in prompt_lower:
        return "गेहूं में पीलापन आ रहा है, क्या करूँ?"
    else:
        # Fallback based on calendar/default
        return "फसल की सिंचाई करने का सही समय और तरीका क्या है?"

def generate_mock(prompt, system="", image_path=None, audio_path=None):
    """Simulate streaming for the mock backend."""
    response = ""
    
    # 1. Handle Voice Audio Mock ASR
    if audio_path:
        transcription = mock_transcribe_audio(audio_path, prompt)
        response += f"[🎙️ **आवाज का अनुवाद (ASR):** \"{transcription}\"]\n\n"
        prompt = transcription
        
    prompt_lower = prompt.lower()
    
    # 2. Handle Leaf Crop Image Mock Vision
    if image_path:
        response += (
            "📸 **छवि विश्लेषण (Image Analysis):**\n"
            "पत्ती की सतह पर भूरे-काले धब्बे और झुलसा हुआ भाग दिखाई दे रहा है। यह मुख्य रूप से **झुलसा रोग (Blight Disease)** का लक्षण प्रतीत होता है।\n\n"
        )
        if "potato" in prompt_lower or "आलू" in prompt_lower:
            response += (
                "**आलू पिछेती झुलसा रोग निवारण:**\n"
                "1. मैन्कोजेब (Mancozeb) का 2 ग्राम/लीटर पानी में मिलाकर छिड़काव करें।\n"
                "2. संक्रमित पौधों की पत्तियों को खेत से निकाल दें ताकि यह अन्य पौधों में न फैले।"
            )
        else:
            response += (
                "**गेहूं पीला रतुआ या धब्बा रोग निवारण:**\n"
                "1. प्रोपिकोनाजोल २५ ईसी का १ मिली प्रति लीटर पानी में छिड़काव करें।\n"
                "2. खेत में जल जमाव न होने दें और अतिरिक्त यूरिया के प्रयोग से बचें।"
            )
    else:
        # Standard text-based rule responses
        if "पीलापन" in prompt_lower or "yellow" in prompt_lower:
            response += (
                "गेहूं में पीलापन (Yellowing of wheat leaves) नाइट्रोजन की कमी या अधिक सिंचाई के कारण हो सकता है।\n\n"
                "**सलाह:**\n"
                "1. सिंचाई कम करें और मिट्टी में नमी की जांच करें।\n"
                "2. यूरिया (Nitrogen fertilizer) का छिड़काव करें (लगभग 20-25 किलोग्राम प्रति एकड़)।\n"
                "3. यदि समस्या बनी रहती है, तो 0.5% फेरस सल्फेट का छिड़काव करें।"
            )
        elif "झुलसा" in prompt_lower or "blight" in prompt_lower:
            response += (
                "आलू में झुलसा रोग (Blight disease) कवक (fungus) के कारण होता है। यह दो प्रकार का होता है: अगेती और पिछेती झुलसा।\n\n"
                "**सलाह:**\n"
                "1. मैन्коजेब (Mancozeb) या कॉपर ऑक्सीक्लोराइड का 2 ग्राम प्रति लीटर पानी में मिलाकर छिड़काव करें।\n"
                "2. संक्रमित पौधों की पत्तियों को खेत से निकाल दें ताकि यह अन्य पौधों में न फैले।\n"
                "3. रात में अधिक नमी होने पर विशेष ध्यान रखें।"
            )
        elif "सिंचाई" in prompt_lower or "irrigate" in prompt_lower or "water" in prompt_lower:
            response += (
                "गेहूं में सिंचाई की मुख्य 6 अवस्थाएं होती हैं:\n"
                "1. **ताज जड़ विकास (CRI)**: बुवाई के 21-25 दिन बाद (सबसे महत्वपूर्ण)।\n"
                "2. **कल्ले फूटते समय (Tillering)**: बुवाई के 40-45 दिन बाद।\n"
                "3. **गांठ बनते समय (Late Jointing)**: बुवाई के 60-65 दिन बाद।\n"
                "4. **फूल आने पर (Flowering)**: बुवाई के 80-85 दिन बाद।\n"
                "5. **दूधिया अवस्था (Milking)**: बुवाई के 100-105 दिन बाद।\n"
                "6. **दाना पकते समय (Dough)**: बुवाई के 115-120 दिन बाद।"
            )
        elif "ledger" in prompt_lower or "बहीखाता" in prompt_lower or "बेचा" in prompt_lower or "खरीदा" in prompt_lower or "sold" in prompt_lower or "bought" in prompt_lower:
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
            response += (
                "नमस्ते! मैं आपका किसान साथी हूँ। मैं आपको फसल प्रबंधन, सिंचाई, और बहीखाता (ledger) में मदद कर सकता हूँ।\n"
                "आप मुझसे गेहूं या आलू की खेती के बारे में सवाल पूछ सकते हैं, या कोई बिक्री दर्ज करने के लिए कह सकते हैं।"
            )
        
    for word in response.split(" "):
        yield word + " "
        time.sleep(0.04)

def generate_ollama(prompt, system="", image_path=None, audio_path=None):
    """Query the local Ollama server running Gemma 4 E2B."""
    url = "http://localhost:11434/api/generate"
    headers = {"Content-Type": "application/json"}
    
    # Prepend voice transcription if audio is supplied
    voice_prefix = ""
    if audio_path:
        transcription = mock_transcribe_audio(audio_path, prompt)
        voice_prefix = f"[🎙️ **आवाज का अनुवाद (ASR):** \"{transcription}\"]\n\n"
        prompt = f"The user asked by voice: '{transcription}'. Response to this query."

    # Prepare Vision Inputs
    images = []
    if image_path:
        downscaled_path = downscale_image(image_path)
        base64_img = encode_image_to_base64(downscaled_path)
        if base64_img:
            images.append(base64_img)
            prompt = f"Analyze the uploaded crop image and answer: {prompt}"

    full_prompt = f"{system}\n\nUser: {prompt}\nAssistant:" if system else prompt
    
    payload = {
        "model": "gemma4:e2b",
        "prompt": full_prompt,
        "stream": True,
        "options": {
            "think": False,  # Speed-up
            "temperature": 0.3,
            "top_p": 0.9
        }
    }
    
    if images:
        payload["images"] = images

    try:
        response = requests.post(url, headers=headers, json=payload, stream=True, timeout=15)
        if response.status_code != 200:
            yield f"Error: Ollama returned status code {response.status_code}."
            return
            
        if voice_prefix:
            yield voice_prefix
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line.decode('utf-8'))
                text = chunk.get("response", "")
                yield text
    except requests.exceptions.ConnectionError:
        yield "Error: Could not connect to local Ollama. Make sure 'ollama serve' is running."
    except Exception as e:
        yield f"Error calling Ollama: {e}"

def generate_llama_cpp(prompt, system="", image_path=None, audio_path=None):
    """Query the in-process llama-cpp-python model."""
    model = init_llama_cpp()
    if model is None:
        print("[llm.py] Fallback to mock backend.")
        for chunk in generate_mock(prompt, system, image_path, audio_path):
            yield chunk
        return

    # Prepend voice transcription if audio is supplied
    voice_prefix = ""
    if audio_path:
        transcription = mock_transcribe_audio(audio_path, prompt)
        voice_prefix = f"[🎙️ **आवाज का अनुवाद (ASR):** \"{transcription}\"]\n\n"
        prompt = f"The user asked by voice: '{transcription}'. Response to this query."

    if image_path:
        # Note: Llama GGUF text-only files do not support direct image projection without mmproj.
        # We append a placeholder in the text so the LLM knows an image was submitted.
        prompt = f"[📸 छवि अपलोड की गई है / Image uploaded] {prompt}"

    formatted_prompt = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
    
    try:
        response = model(
            formatted_prompt,
            max_tokens=512,
            temperature=0.3,
            top_p=0.9,
            stream=True
        )
        
        if voice_prefix:
            yield voice_prefix
        for chunk in response:
            text = chunk['choices'][0]['text']
            yield text
    except Exception as e:
        yield f"Error running llama.cpp: {e}"

def generate(prompt, system="", image_path=None, audio_path=None, stream=True):
    """Entry point for LLM generation supporting text, image, and voice inputs."""
    print(f"[llm.py] Using backend: {BACKEND}")
    if BACKEND == "ollama":
        generator = generate_ollama(prompt, system, image_path, audio_path)
    elif BACKEND == "llama_cpp":
        generator = generate_llama_cpp(prompt, system, image_path, audio_path)
    else: # mock
        generator = generate_mock(prompt, system, image_path, audio_path)
        
    if stream:
        return generator
    else:
        res = ""
        for chunk in generator:
            res += chunk
        return res
