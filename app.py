import os
import pandas as pd
import json
import datetime
import gradio as gr
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi import Form, UploadFile, File, FastAPI
from pydantic import BaseModel

# Set backend before imports to trigger appropriate load
try:
    import llama_cpp
    default_backend = "llama_cpp"
except ImportError:
    default_backend = "mock"
os.environ["BACKEND"] = os.environ.get("BACKEND", default_backend)

import src.llm as llm
import src.rag as rag
import src.contacts as contacts
import src.ledger as ledger

# Preloaded data files
CROP_CALENDAR_PATH = os.path.dirname(os.path.abspath(__file__)) + "/src/data/crop_calendar.csv"
PROFILE_PATH = os.path.dirname(os.path.abspath(__file__)) + "/src/data/user_profile.json"

# Translatable strings database
STRINGS = {
    "en": {
        "title": "🚜 Kisan-Sathi (Farmer Friend)",
        "subtitle": "Your personal offline agricultural assistant",
        "save_success": "Entry saved successfully!",
        "save_fail": "Error saving entry."
    },
    "hi": {
        "title": "🚜 किसान-साथी (Kisan-Sathi)",
        "subtitle": "आपका अपना ऑफलाइन कृषि मित्र और बहीखाता सहायक",
        "save_success": "लेनदेन सफलतापूर्वक सहेजा गया!",
        "save_fail": "बचत करने में त्रुटि।"
    }
}

# User Profile Management
def load_user_profile():
    if os.path.exists(PROFILE_PATH):
        try:
            with open(PROFILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[app.py] Error loading profile: {e}")
    return None

def save_user_profile(name, state, district):
    profile = {"name": name, "state": state, "district": district}
    try:
        os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
        with open(PROFILE_PATH, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[app.py] Error saving profile: {e}")
        return False

# Proactive Nudge logic based on calendar and season
def get_proactive_nudge(crop, lang):
    today = datetime.date.today()
    month = today.month
    day = today.day
    
    if crop.lower() == "wheat":
        if month == 11:
            stage_en = "Sowing (बुवाई) - Nov 15 to Dec 15"
            advice_en = "Sow at 4-5 cm depth. Seed rate: 40-50 kg/acre. Apply DAP."
            advice_hi = "४-५ सेमी गहराई पर बोएं। यूरिया और डीएपी का प्रयोग करें।"
        elif month == 12:
            stage_en = "CRI Irrigation (सिंचाई - CRI) - Dec 05 to Dec 15"
            advice_en = "21-25 days after sowing. Critical root development stage."
            advice_hi = "बुवाई के २१-२५ दिन बाद। जड़ विकास के लिए सबसे महत्वपूर्ण सिंचाई।"
        elif month == 1:
            stage_en = "Tillering (कल्ले फूटना) - Dec 25 to Jan 10"
            advice_en = "Apply first top dressing of Urea (40 kg/acre) and perform weeding."
            advice_hi = "यूरिया की पहली टॉप ड्रेसिंग (४० किग्रा/एकड़) करें और निराई करें।"
        elif month == 2:
            stage_en = "Flowering (फूल आना) - Jan 25 to Feb 15"
            advice_en = "Maintain light moisture. Crucial for grain yield."
            advice_hi = "हल्की नमी बनाए रखें। दाना बनने की प्रक्रिया के लिए महत्वपूर्ण।"
        elif month in [4, 5]:
            stage_en = "Harvesting (कटाई) - Apr 01 to Apr 30"
            advice_en = "Harvest when grains are dry and golden (moisture < 14%)."
            advice_hi = "फसल सुनहरी होने और दाने में १४% से कम नमी होने पर कटाई करें।"
        else:
            stage_en = "Upcoming: Sowing (बुवाई) starts Nov 15"
            advice_en = "Prepare field by deep ploughing and testing soil during dry months."
            advice_hi = "गर्मियों में गहरी जुताई करें और मिट्टी का परीक्षण करवाएं।"
    else: # Potato
        if month in [10, 11] and day <= 10:
            stage_en = "Sowing (बुवाई) - Oct 15 to Nov 10"
            advice_en = "Use certified seed tubers. Spacing 60x20 cm. Apply NPK."
            advice_hi = "प्रमाणित बीज कंदों का प्रयोग करें। ६०x२० सेमी दूरी रखें।"
        elif month == 11:
            stage_en = "Earthing Up (मिट्टी चढ़ाना) - Nov 15 to Nov 30"
            advice_en = "Apply Urea and mound soil around stems 25 days post-sowing."
            advice_hi = "बुवाई के २५ दिन बाद यूरिया डालें और पौधों के तने के चारों ओर मिट्टी चढ़ाएं।"
        elif month in [12, 1] and (month == 12 or day <= 15):
            stage_en = "Blight Monitoring (झुलसा निगरानी) - Dec 01 to Jan 15"
            advice_en = "Watch for dark spots. Spray Mancozeb (2g/L) on cloudy/foggy days."
            advice_hi = "पत्तियों पर काले धब्बों की निगरानी करें। फफूंदनाशक का छिड़काव करें।"
        elif month in [2, 3]:
            stage_en = "Harvesting (कटाई) - Feb 15 to Mar 15"
            advice_en = "Cut foliage 10 days before harvest to thicken potato skin."
            advice_hi = "खुदाई से १० दिन पहले सिंचाई रोकें और डंठल काट लें ताकि छिलका सख्त हो।"
        else:
            stage_en = "Upcoming: Sowing (बुवाई) starts Oct 15"
            advice_en = "Procure certified seeds from cold storage and keep them in shade."
            advice_hi = "कोल्ड स्टोरेज से प्रमाणित बीज खरीदें और उन्हें छाया में रखें।"

    if lang == "hi":
        return f"💡 **इस सप्ताह आपके खेत पर ({crop}):** {stage_en}\n📌 **सलाह:** {advice_hi}"
    else:
        return f"💡 **This week on your farm ({crop}):** {stage_en}\n📌 **Advice:** {advice_en}"

# Load crop calendar data helper
def load_calendar(crop):
    try:
        df = pd.read_csv(CROP_CALENDAR_PATH)
        return df[df["Crop"].str.lower() == crop.lower()]
    except Exception as e:
        print(f"[app.py] Error loading crop calendar: {e}")
        return pd.DataFrame()

def parse_ledger_text(text, lang):
    """Parses natural language transaction using LLM helper."""
    if not text.strip():
        return "today", "", "", 0, "sale"
        
    extracted = ledger.parse_transaction(text, lambda p, system, stream: llm.generate(p, system, stream=stream))
    
    return (
        extracted.get("date", "today"),
        extracted.get("item", ""),
        extracted.get("qty", ""),
        extracted.get("price", 0),
        extracted.get("type", "sale")
    )

# Pydantic Schemas for JSON endpoints
class ProfileSaveRequest(BaseModel):
    name: str
    state: str
    district: str

class ParseLedgerRequest(BaseModel):
    text: str
    lang: str

class SaveLedgerRequest(BaseModel):
    date: str
    item: str
    qty: str
    price: float
    type: str
    lang: str

# Instantiate FastAPI App
app = FastAPI()

# Mount static files folder
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

# Root path handler to serve the custom frontend Single Page App
@app.get("/", response_class=HTMLResponse)
def get_homepage():
    index_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()

# Profile Endpoints
@app.get("/api/profile")
def get_profile():
    profile = load_user_profile()
    return profile if profile else {}

@app.post("/api/profile")
def post_profile(req: ProfileSaveRequest):
    success = save_user_profile(req.name, req.state, req.district)
    return {"success": success}

# Proactive Nudge Endpoint
@app.get("/api/nudge/{crop}/{lang}")
def get_nudge(crop: str, lang: str):
    nudge = get_proactive_nudge(crop, lang)
    return {"nudge": nudge}

# Calendar Endpoint
@app.get("/api/calendar/{crop}")
def get_calendar(crop: str):
    calendar_df = load_calendar(crop)
    if calendar_df.empty:
        return []
    return calendar_df.to_dict(orient="records")

# Contacts Endpoint
@app.get("/api/contacts")
def get_contacts():
    return contacts.load_contacts()

# Ledger Endpoints
@app.post("/api/ledger/parse")
def post_ledger_parse(req: ParseLedgerRequest):
    parsed = parse_ledger_text(req.text, req.lang)
    return {
        "date": parsed[0],
        "item": parsed[1],
        "qty": parsed[2],
        "price": parsed[3],
        "type": parsed[4]
    }

@app.post("/api/ledger/save")
def post_ledger_save(req: SaveLedgerRequest):
    success = ledger.add_entry(req.date, req.item, req.qty, req.price, req.type)
    msg = STRINGS[req.lang]["save_success"] if success else STRINGS[req.lang]["save_fail"]
    return {"success": success, "message": msg}

@app.get("/api/ledger/stats")
def get_ledger_stats():
    df, summary = ledger.get_ledger_data()
    transactions = df.to_dict(orient="records")
    return {
        "summary": summary,
        "transactions": transactions
    }

# Chatbot Multimodal Streaming API
@app.post("/api/ask")
async def post_ask(
    message: str = Form(""),
    lang: str = Form("hi"),
    crop: str = Form("Wheat"),
    history: str = Form("[]"),
    image: UploadFile = File(None),
    audio: UploadFile = File(None)
):
    # Save uploaded media files locally in a temp folder
    image_path = None
    audio_path = None
    
    # Load profile details dynamically to customize prompt metadata
    profile = load_user_profile() or {}
    user_name = profile.get("name", "Ramesh Kumar")
    user_state = profile.get("state", "Uttar Pradesh")
    user_district = profile.get("district", "Kanpur Dehat")
    
    history_list = []
    if history:
        try:
            history_list = json.loads(history)
        except Exception as e:
            print(f"[app.py] Error parsing history: {e}")

    temp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp")
    os.makedirs(temp_dir, exist_ok=True)
    
    if image and image.filename:
        image_path = os.path.join(temp_dir, image.filename)
        with open(image_path, "wb") as f:
            f.write(await image.read())
            
    if audio and audio.filename:
        audio_path = os.path.join(temp_dir, audio.filename)
        with open(audio_path, "wb") as f:
            f.write(await audio.read())

    async def event_generator():
        # Resolve user message query
        check_text = message
        if audio_path:
            check_text = llm.mock_transcribe_audio(audio_path, message)
            
        # Emergency safety bypass router
        is_emergency, warning_msg = contacts.check_emergency_query(check_text)
        if is_emergency:
            yield warning_msg
            # Cleanup temp files
            if image_path and os.path.exists(image_path):
                try: os.remove(image_path)
                except: pass
            if audio_path and os.path.exists(audio_path):
                try: os.remove(audio_path)
                except: pass
            return

        # Local agricultural RAG context retrieval
        grounding_text, sources = rag.retrieve_guides(check_text, crop, lang)
        if grounding_text:
            source_cite = "Sources used: " + ", ".join(sources)
            system_prompt = (
                f"You are Kisan-Sathi, a friendly agricultural expert helping {user_name} in {user_district}, {user_state}.\n"
                f"Talk in {lang}.\n"
                f"Here is verified agricultural guide context regarding the question:\n{grounding_text}\n"
                f"Provide a short, direct answer in a friendly, conversational tone. Ground your answer in this context. "
                f"Cite the source at the very end as: '{source_cite}'."
            )
        else:
            system_prompt = (
                f"You are Kisan-Sathi, a friendly agricultural expert helping {user_name} in {user_district}, {user_state}.\n"
                f"Talk in {lang}.\n"
                f"Advise them on {crop} crop management using best practices for {user_district}, {user_state}. "
                f"Suggest contacting a local agricultural officer for specific localized chemical treatments if unsure."
            )

        # Run backend LLM generation
        response_stream = llm.generate(
            check_text,
            system=system_prompt,
            image_path=image_path,
            audio_path=audio_path,
            history=history_list,
            stream=True
        )
        
        for chunk in response_stream:
            if chunk.startswith("JSON_OUTPUT:"):
                continue
            yield chunk
            
        # Clean up temp files
        if image_path and os.path.exists(image_path):
            try: os.remove(image_path)
            except: pass
        if audio_path and os.path.exists(audio_path):
            try: os.remove(audio_path)
            except: pass

    return StreamingResponse(event_generator(), media_type="text/plain")

# Fallback Gradio interface
def gradio_chat_respond(message, history):
    formatted_history = []
    if history:
        for turn in history:
            if isinstance(turn, dict):
                formatted_history.append(turn)
            elif isinstance(turn, (list, tuple)) and len(turn) == 2:
                formatted_history.append({"role": "user", "content": turn[0]})
                formatted_history.append({"role": "assistant", "content": turn[1]})
                
    response_stream = llm.generate(
        message,
        system="You are Kisan-Sathi, a friendly agricultural expert.",
        history=formatted_history,
        stream=True
    )
    response_accumulator = ""
    for chunk in response_stream:
        if chunk.startswith("JSON_OUTPUT:"):
            continue
        response_accumulator += chunk
        yield response_accumulator

demo = gr.ChatInterface(
    gradio_chat_respond,
    title="किसान-साथी (Kisan-Sathi) Fallback",
    description="Ask Sathi anything about farming, or use the custom home page at http://localhost:7860/"
)

app = gr.mount_gradio_app(app, demo, path="/gradio")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=7860)
