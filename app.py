import os
import gradio as gr
import pandas as pd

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

# Run first-time contact bootstrap search on startup
print("[app.py] Initializing local database and running contact bootstrap...")
loaded_contacts = contacts.load_contacts()

# Preloaded data files
CROP_CALENDAR_PATH = os.path.dirname(os.path.abspath(__file__)) + "/src/data/crop_calendar.csv"

# Translatable strings database
STRINGS = {
    "en": {
        "title": "🚜 Kisan-Sathi (Farmer Friend)",
        "subtitle": "Your personal offline agricultural assistant",
        "crop_select": "Select Crop / फसल चुनें",
        "lang_select": "Select Language / भाषा चुनें",
        "ask_tab": "💬 Ask Sathi (सलाहकार)",
        "ledger_tab": "📓 Digital Ledger (बहीखाता)",
        "calendar_tab": "📅 Crop Calendar (कैलेंडर)",
        "contacts_tab": "📞 Local Contacts (संपर्क)",
        "chat_placeholder": "Ask Sathi about pests, irrigation, or fertilizer...",
        "submit_btn": "Send Question",
        "clear_btn": "Clear Chat",
        "preset_title": "Quick presets (क्विक प्रश्न):",
        "ledger_input_lbl": "Write transaction (e.g. 'sold 40kg wheat for 1200 rupees today')",
        "ledger_parse_btn": "Extract Details",
        "ledger_form_title": "Verify & Correct Details",
        "ledger_date": "Date",
        "ledger_item": "Item",
        "ledger_qty": "Quantity",
        "ledger_price": "Price (INR)",
        "ledger_type": "Transaction Type",
        "ledger_save_btn": "Save & Append to Ledger",
        "ledger_summary_title": "Ledger Summary",
        "ledger_income": "Total Income (आय): ₹",
        "ledger_expense": "Total Expense (व्यय): ₹",
        "ledger_balance": "Net Savings (बचत): ₹",
        "ledger_table_title": "All Transactions",
        "calendar_title": "Crop Calendar & Field Guide",
        "contacts_title": "Verified Local Agri-Officers & Helplines",
        "contacts_desc": "Critical agricultural officer details. Safety-related questions (e.g., pesticide poisoning, distress) bypass the LLM and display direct call links instantly.",
        "bootstrap_status": f"Status: Offline database ready. Loaded {len(loaded_contacts)} active contacts.",
        "save_success": "Entry saved successfully!",
        "save_fail": "Error saving entry."
    },
    "hi": {
        "title": "🚜 किसान-साथी (Kisan-Sathi)",
        "subtitle": "आपका अपना ऑफलाइन कृषि मित्र और बहीखाता सहायक",
        "crop_select": "Select Crop / फसल चुनें",
        "lang_select": "Select Language / भाषा चुनें",
        "ask_tab": "💬 साथी से पूछें",
        "ledger_tab": "📓 डिजिटल बहीखाता",
        "calendar_tab": "📅 फसल कैलेंडर",
        "contacts_tab": "📞 स्थानीय संपर्क",
        "chat_placeholder": "साथी से कीटनाशक, सिंचाई, या उर्वरक के बारे में पूछें...",
        "submit_btn": "सवाल पूछें",
        "clear_btn": "चैट साफ़ करें",
        "preset_title": "त्वरित प्रश्न (Quick Questions):",
        "ledger_input_lbl": "लेनदेन लिखें (उदा. 'मैंने आज 1200 रुपये में 40 किलो गेहूं बेचा')",
        "ledger_parse_btn": "विवरण निकालें",
        "ledger_form_title": "विवरण की जांच और सुधार करें",
        "ledger_date": "तारीख",
        "ledger_item": "सामग्री",
        "ledger_qty": "मात्रा",
        "ledger_price": "मूल्य (रुपये)",
        "ledger_type": "लेनदेन का प्रकार",
        "ledger_save_btn": "सहेजें और बहीखाता में जोड़ें",
        "ledger_summary_title": "बहीखाता सारांश",
        "ledger_income": "कुल आय: ₹",
        "ledger_expense": "कुल व्यय: ₹",
        "ledger_balance": "कुल बचत: ₹",
        "ledger_table_title": "सभी लेनदेन",
        "calendar_title": "फसल कैलेंडर और मार्गदर्शिका",
        "contacts_title": "सत्यापित स्थानीय कृषि अधिकारी और हेल्पलाइन",
        "contacts_desc": "स्थानीय कृषि अधिकारियों के नंबर। आपातकालीन या सुरक्षा प्रश्नों (जैसे जहर, कीटनाशक प्रभाव, ऋण हताशा) के लिए सहायता संदेश और नंबर तुरंत प्रदर्शित किए जाते हैं।",
        "bootstrap_status": f"स्थिति: ऑफलाइन डेटाबेस तैयार। {len(loaded_contacts)} सक्रिय संपर्क लोड किए गए।",
        "save_success": "लेनदेन सफलतापूर्वक सहेजा गया!",
        "save_fail": "बचत करने में त्रुटि।"
    }
}

PRESET_QUESTIONS = {
    "Wheat": {
        "hi": [
            "गेहूं में पीलापन आ रहा है, क्या करूँ?",
            "गेहूं की सिंचाई की CRI अवस्था कब आती है?",
            "गेहूं के लिए खाद का सही अनुपात क्या है?"
        ],
        "en": [
            "Wheat leaves are turning yellow, what should I do?",
            "When should I irrigate wheat?",
            "What fertilizer ratio is recommended for wheat?"
        ]
    },
    "Potato": {
        "hi": [
            "आलू में झुलसा रोग (blight) से कैसे बचाएं?",
            "आलू पर मिट्टी कब और कैसे चढ़ानी चाहिए?",
            "आलू बोने की दूरी और गहराई कितनी होनी चाहिए?"
        ],
        "en": [
            "How to protect potatoes from late blight?",
            "When should earthing up be done for potatoes?",
            "What spacing should be used for potato planting?"
        ]
    }
}

# Load crop calendar data helper
def load_calendar(crop):
    try:
        df = pd.read_csv(CROP_CALENDAR_PATH)
        return df[df["Crop"].str.lower() == crop.lower()]
    except Exception as e:
        print(f"[app.py] Error loading crop calendar: {e}")
        return pd.DataFrame()

# Formats contacts directory as HTML for the contacts tab
def get_contacts_html():
    contacts_list = contacts.load_contacts()
    html = "<div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-top: 15px;'>"
    for c in contacts_list:
        html += f"""
        <div style='background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); padding: 16px; border-radius: 12px; backdrop-filter: blur(5px);'>
            <h4 style='margin:0 0 8px 0; color: #10b981; font-size: 1.15rem;'>{c['name']}</h4>
            <p style='margin: 0 0 6px 0; font-size: 0.95rem; color: #d1d5db;'>💼 <b>Role:</b> {c['role']}</p>
            <p style='margin: 0 0 6px 0; font-size: 1.1rem; color: #f59e0b;'>📞 <b>Phone:</b> <a href='tel:{c['phone']}' style='color: #f59e0b; text-decoration: underline;'>{c['phone']}</a></p>
            <p style='margin: 0; font-size: 0.85rem; color: #9ca3af;'>✉️ <b>Email:</b> {c['email']}</p>
        </div>
        """
    html += "</div>"
    return html

# Gradio page callbacks
def change_language_or_crop(lang, crop):
    """Updates the UI texts and calendar based on language and crop selection."""
    s = STRINGS[lang]
    presets = PRESET_QUESTIONS[crop][lang]
    calendar_df = load_calendar(crop)
    
    # We update all dynamic labels and tables
    updates = [
        gr.update(value=s["title"]),
        gr.update(value=s["subtitle"]),
        gr.update(label=s["ask_tab"]),
        gr.update(label=s["ledger_tab"]),
        gr.update(label=s["calendar_tab"]),
        gr.update(label=s["contacts_tab"]),
        gr.update(placeholder=s["chat_placeholder"]),
        gr.update(value=s["submit_btn"]),
        gr.update(value=s["clear_btn"]),
        gr.update(value=f"### {s['preset_title']}"),
        gr.update(value=presets[0]),
        gr.update(value=presets[1]),
        gr.update(value=presets[2]),
        gr.update(label=s["ledger_input_lbl"]),
        gr.update(value=s["ledger_parse_btn"]),
        gr.update(value=f"### {s['ledger_form_title']}"),
        gr.update(label=s["ledger_date"]),
        gr.update(label=s["ledger_item"]),
        gr.update(label=s["ledger_qty"]),
        gr.update(label=s["ledger_price"]),
        gr.update(label=s["ledger_type"]),
        gr.update(value=s["ledger_save_btn"]),
        gr.update(value=f"### {s['ledger_summary_title']}"),
        gr.update(value=f"### {s['ledger_table_title']}"),
        gr.update(value=calendar_df),
        gr.update(value=f"### {s['calendar_title']}"),
        gr.update(value=f"### {s['contacts_title']}"),
        gr.update(value=s["contacts_desc"]),
        gr.update(value=s["bootstrap_status"])
    ]
    return updates

def chatbot_respond(message, chat_history, lang, crop):
    """
    Handles farmer queries in chat.
    Checks for safety routing, retrieves crop advice context, and streams the LLM response.
    """
    if not message.strip():
        return "", chat_history

    # Append user question to history
    chat_history.append({"role": "user", "content": message})
    yield "", chat_history

    # Step 1: Emergency Keyword Check (Safety Routing)
    is_emergency, warning_msg = contacts.check_emergency_query(message)
    if is_emergency:
        chat_history.append({"role": "assistant", "content": warning_msg})
        yield "", chat_history
        return

    # Step 2: Retrieve local advice context (Mock RAG)
    grounding_text, sources = rag.retrieve_guides(message, crop, lang)
    
    # Construct System Prompt based on whether grounding is available
    if grounding_text:
        source_cite = "Sources used: " + ", ".join(sources)
        system_prompt = (
            f"You are Kisan-Sathi, a friendly agricultural expert helping Ramesh Kumar in Kanpur Dehat, UP.\n"
            f"Talk in {lang}.\n"
            f"Here is verified agricultural guide context regarding the question:\n{grounding_text}\n"
            f"Provide a short, direct answer in a friendly, conversational tone. Ground your answer in this context. "
            f"Cite the source at the very end as: '{source_cite}'."
        )
    else:
        system_prompt = (
            f"You are Kisan-Sathi, a friendly agricultural expert helping Ramesh Kumar in Kanpur Dehat, UP.\n"
            f"Talk in {lang}.\n"
            f"Advise them on {crop} crop management using best practices for Kanpur Dehat, Uttar Pradesh. "
            f"Suggest contacting a local agricultural officer for specific localized chemical treatments if unsure."
        )

    # Step 3: Stream LLM Generation
    chat_history.append({"role": "assistant", "content": ""})
    
    response_stream = llm.generate(message, system=system_prompt, stream=True)
    for partial_response in response_stream:
        # Ignore mock JSON signals in chat
        if partial_response.startswith("JSON_OUTPUT:"):
            continue
        chat_history[-1]["content"] = partial_response
        yield "", chat_history

def parse_ledger_text(text, lang):
    """Parses natural language transaction using LLM helper."""
    if not text.strip():
        return "today", "", "", 0, "sale"
        
    extracted = ledger.parse_transaction(text, lambda p, system, stream: llm.generate(p, system, stream))
    
    return (
        extracted.get("date", "today"),
        extracted.get("item", ""),
        extracted.get("qty", ""),
        extracted.get("price", 0),
        extracted.get("type", "sale")
    )

def save_ledger_entry(date, item, qty, price, trans_type, lang):
    """Saves transaction to CSV and updates statistics."""
    success = ledger.add_entry(date, item, qty, price, trans_type)
    msg = STRINGS[lang]["save_success"] if success else STRINGS[lang]["save_fail"]
    
    # Reload ledger data
    df, summary = ledger.get_ledger_data()
    
    s = STRINGS[lang]
    summary_html = f"""
    <div style='display: flex; justify-content: space-around; gap: 15px; margin: 15px 0;'>
        <div style='background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.3); padding: 15px 25px; border-radius: 12px; text-align: center; flex: 1;'>
            <h4 style='margin:0; color: #10b981; font-size: 0.95rem;'>{s['ledger_income'].split(':')[0]}</h4>
            <p style='margin: 5px 0 0 0; font-size: 1.5rem; font-weight:700; color: #10b981;'>₹{summary['income']}</p>
        </div>
        <div style='background: rgba(239,68,68,0.15); border: 1px solid rgba(239,68,68,0.3); padding: 15px 25px; border-radius: 12px; text-align: center; flex: 1;'>
            <h4 style='margin:0; color: #ef4444; font-size: 0.95rem;'>{s['ledger_expense'].split(':')[0]}</h4>
            <p style='margin: 5px 0 0 0; font-size: 1.5rem; font-weight:700; color: #ef4444;'>₹{summary['expense']}</p>
        </div>
        <div style='background: rgba(245,158,11,0.15); border: 1px solid rgba(245,158,11,0.3); padding: 15px 25px; border-radius: 12px; text-align: center; flex: 1;'>
            <h4 style='margin:0; color: #f59e0b; font-size: 0.95rem;'>{s['ledger_balance'].split(':')[0]}</h4>
            <p style='margin: 5px 0 0 0; font-size: 1.5rem; font-weight:700; color: #f59e0b;'>₹{summary['balance']}</p>
        </div>
    </div>
    """
    
    return gr.update(value=msg, visible=True), df, gr.update(value=summary_html), "", "", "", 0

def load_initial_ledger_html(lang):
    """Loads ledger stats on app launch."""
    df, summary = ledger.get_ledger_data()
    s = STRINGS[lang]
    summary_html = f"""
    <div style='display: flex; justify-content: space-around; gap: 15px; margin: 15px 0;'>
        <div style='background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.3); padding: 15px 25px; border-radius: 12px; text-align: center; flex: 1;'>
            <h4 style='margin:0; color: #10b981; font-size: 0.95rem;'>{s['ledger_income'].split(':')[0]}</h4>
            <p style='margin: 5px 0 0 0; font-size: 1.5rem; font-weight:700; color: #10b981;'>₹{summary['income']}</p>
        </div>
        <div style='background: rgba(239,68,68,0.15); border: 1px solid rgba(239,68,68,0.3); padding: 15px 25px; border-radius: 12px; text-align: center; flex: 1;'>
            <h4 style='margin:0; color: #ef4444; font-size: 0.95rem;'>{s['ledger_expense'].split(':')[0]}</h4>
            <p style='margin: 5px 0 0 0; font-size: 1.5rem; font-weight:700; color: #ef4444;'>₹{summary['expense']}</p>
        </div>
        <div style='background: rgba(245,158,11,0.15); border: 1px solid rgba(245,158,11,0.3); padding: 15px 25px; border-radius: 12px; text-align: center; flex: 1;'>
            <h4 style='margin:0; color: #f59e0b; font-size: 0.95rem;'>{s['ledger_balance'].split(':')[0]}</h4>
            <p style='margin: 5px 0 0 0; font-size: 1.5rem; font-weight:700; color: #f59e0b;'>₹{summary['balance']}</p>
        </div>
    </div>
    """
    return summary_html

# Building Gradio Interface
with gr.Blocks() as demo:
    # App State variables
    lang_state = gr.State(value="hi")
    crop_state = gr.State(value="Wheat")
    
    # Header Section
    with gr.Row(elem_classes="welcome-box"):
        with gr.Column(scale=4):
            app_title = gr.Markdown("## 🚜 किसान-साथी (Kisan-Sathi)")
            app_subtitle = gr.Markdown("### आपका अपना ऑफलाइन कृषि मित्र और बहीखाता सहायक")
        with gr.Column(scale=1):
            lang_dropdown = gr.Dropdown(
                choices=[("English", "en"), ("हिन्दी", "hi")],
                value="hi",
                label="Language / भाषा",
                interactive=True
            )
            crop_dropdown = gr.Dropdown(
                choices=["Wheat", "Potato"],
                value="Wheat",
                label="Crop / फसल",
                interactive=True
            )
            
    # Main Tabs
    with gr.Tabs() as tabs:
        # Tab 1: Ask Sathi (Chatbot)
        with gr.Tab(label="💬 साथी से पूछें", id=0) as ask_tab:
            chatbot = gr.Chatbot(elem_classes="chatbot-wrap", height=400)
            
            with gr.Row():
                chat_input = gr.Textbox(
                    placeholder="साथी से कीटनाशक, सिंचाई, या उर्वरक के बारे में पूछें...",
                    scale=4,
                    show_label=False
                )
                chat_submit_btn = gr.Button("सवाल पूछें", variant="primary", scale=1)
                
            with gr.Row():
                chat_clear_btn = gr.Button("चैट साफ़ करें", variant="secondary", size="sm")
            
            # Quick Presets
            presets_header = gr.Markdown("### त्वरित प्रश्न (Quick Questions):")
            with gr.Row(elem_classes="presets-container"):
                preset1 = gr.Button(PRESET_QUESTIONS["Wheat"]["hi"][0], variant="secondary", size="sm")
                preset2 = gr.Button(PRESET_QUESTIONS["Wheat"]["hi"][1], variant="secondary", size="sm")
                preset3 = gr.Button(PRESET_QUESTIONS["Wheat"]["hi"][2], variant="secondary", size="sm")

        # Tab 2: Digital Ledger
        with gr.Tab(label="📓 डिजिटल बहीखाता", id=1) as ledger_tab:
            ledger_title = gr.Markdown("### बहीखाता सारांश")
            
            # Metric indicators
            ledger_summary_html = gr.HTML(value=load_initial_ledger_html("hi"))
            
            with gr.Row():
                ledger_text_input = gr.Textbox(
                    label="लेनदेन लिखें (उदा. 'मैंने आज 1200 रुपये में 40 किलो गेहूं बेचा')",
                    placeholder="लिखें...",
                    scale=4
                )
                ledger_extract_btn = gr.Button("विवरण निकालें", variant="primary", scale=1)
                
            # Verification Form
            form_header = gr.Markdown("### विवरण की जांच और सुधार करें")
            with gr.Row():
                form_date = gr.Textbox(label="तारीख", value="today")
                form_item = gr.Textbox(label="सामग्री", value="")
                form_qty = gr.Textbox(label="मात्रा", value="")
                form_price = gr.Number(label="मूल्य (रुपये)", value=0)
                form_type = gr.Dropdown(choices=[("बिक्री (Sale)", "sale"), ("खरीद (Purchase)", "purchase")], label="लेनदेन का प्रकार", value="sale")
                
            ledger_save_btn = gr.Button("सहेजें और बहीखाता में जोड़ें", variant="primary")
            ledger_status_msg = gr.Markdown(visible=False)
            
            # Data Table
            ledger_table_title = gr.Markdown("### सभी लेनदेन")
            initial_df, _ = ledger.get_ledger_data()
            ledger_table = gr.DataFrame(value=initial_df, interactive=False)

        # Tab 3: Crop Calendar
        with gr.Tab(label="📅 फसल कैलेंडर", id=2) as calendar_tab:
            calendar_title = gr.Markdown("### फसल कैलेंडर और मार्गदर्शिका")
            initial_cal = load_calendar("Wheat")
            calendar_table = gr.DataFrame(value=initial_cal, interactive=False)

        # Tab 4: Contacts
        with gr.Tab(label="📞 स्थानीय संपर्क", id=3) as contacts_tab:
            contacts_title = gr.Markdown("### सत्यापित स्थानीय कृषि अधिकारी और हेल्पलाइन")
            contacts_desc = gr.Markdown(
                "स्थानीय कृषि अधिकारियों के नंबर। आपातकालीन या सुरक्षा प्रश्नों (जैसे जहर, कीटनाशक प्रभाव, ऋण हताशा) "
                "के लिए सहायता संदेश और नंबर तुरंत प्रदर्शित किए जाते हैं।"
            )
            contacts_html_grid = gr.HTML(value=get_contacts_html())

    # Bottom status bar
    status_bar = gr.Markdown(f"स्थिति: ऑफलाइन डेटाबेस तैयार। {len(loaded_contacts)} सक्रिय संपर्क लोड किए गए।")

    # Wire up state transitions for crop/language change
    def on_selection_change(lang, crop):
        # Trigger updates to UI texts, calendars and contacts
        return change_language_or_crop(lang, crop) + [lang, crop]

    # Map output components to elements list
    elements_to_update = [
        app_title, app_subtitle,
        ask_tab, ledger_tab, calendar_tab, contacts_tab,
        chat_input, chat_submit_btn, chat_clear_btn,
        presets_header, preset1, preset2, preset3,
        ledger_text_input, ledger_extract_btn,
        form_header, form_date, form_item, form_qty, form_price, form_type, ledger_save_btn,
        ledger_title, ledger_table_title,
        calendar_table, calendar_title,
        contacts_title, contacts_desc,
        status_bar
    ]
    
    # Selection change bindings
    gr.on(
        triggers=[lang_dropdown.change, crop_dropdown.change],
        fn=on_selection_change,
        inputs=[lang_dropdown, crop_dropdown],
        outputs=elements_to_update + [lang_state, crop_state]
    )

    # Chat handlers
    gr.on(
        triggers=[chat_input.submit, chat_submit_btn.click],
        fn=chatbot_respond,
        inputs=[chat_input, chatbot, lang_state, crop_state],
        outputs=[chat_input, chatbot]
    )
    
    chat_clear_btn.click(lambda: [], outputs=[chatbot])

    # Preset question handlers
    preset1.click(lambda p, c, l: chatbot_respond(p, c, l, crop_state.value), inputs=[preset1, chatbot, lang_state], outputs=[chat_input, chatbot])
    preset2.click(lambda p, c, l: chatbot_respond(p, c, l, crop_state.value), inputs=[preset2, chatbot, lang_state], outputs=[chat_input, chatbot])
    preset3.click(lambda p, c, l: chatbot_respond(p, c, l, crop_state.value), inputs=[preset3, chatbot, lang_state], outputs=[chat_input, chatbot])

    # Ledger Handlers
    ledger_extract_btn.click(
        fn=parse_ledger_text,
        inputs=[ledger_text_input, lang_state],
        outputs=[form_date, form_item, form_qty, form_price, form_type]
    )
    
    ledger_save_btn.click(
        fn=save_ledger_entry,
        inputs=[form_date, form_item, form_qty, form_price, form_type, lang_state],
        outputs=[ledger_status_msg, ledger_table, ledger_summary_html, form_date, form_item, form_qty, form_price]
    )

if __name__ == "__main__":
    # Bind to 0.0.0.0:7860 for Docker container routing
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        css="assets/custom.css"
    )
