import os
import json
import urllib.parse
import re

# Storage location for contacts
CONTACTS_DIR = os.path.dirname(os.path.abspath(__file__)) + "/data"
CONTACTS_FILE = CONTACTS_DIR + "/contacts.json"

# High-fidelity seed contact database for Kanpur Dehat, Uttar Pradesh
SEED_CONTACTS = [
    {
        "name": "District Agriculture Officer (जिला कृषि अधिकारी)",
        "role": "General Agriculture Support & Schemes",
        "phone": "+91 7839882512",
        "email": "dao-kanpurdehat@up.gov.in"
    },
    {
        "name": "Deputy Agriculture Director (उप कृषि निदेशक)",
        "role": "Administrative & High-level Approvals",
        "phone": "+91 7839882510",
        "email": "ddag-kanpurdehat@up.gov.in"
    },
    {
        "name": "Krishi Vigyan Kendra (केवीके दिलीप नगर)",
        "role": "Scientific Crop Research, Advisory & Training",
        "phone": "+91 9935796178",
        "email": "kvk.kanpurdehat@icar.gov.in"
    },
    {
        "name": "Agricultural Defense Officer (कृषि रक्षा अधिकारी)",
        "role": "Pest Outbreak & Pesticide Regulations",
        "phone": "+91 7839882511",
        "email": "ado-kanpurdehat@up.gov.in"
    },
    {
        "name": "Kisan Call Center (किसान कॉल सेंटर)",
        "role": "National Farmer Advisory Toll-Free Help",
        "phone": "18001801551",
        "email": "kcc-dac@gov.in"
    },
    {
        "name": "Chief Development Officer (मुख्य विकास अधिकारी)",
        "role": "District Development & Grievance Redressal",
        "phone": "+91 9454465006",
        "email": "cdo-kanpurdehat@up.gov.in"
    }
]

# Emergency safety keywords (Hindi and English)
SAFETY_KEYWORDS = [
    r"zahar", r"poison", r"जहर", r"कीटनाशक जहर",
    r"suicide", r"आत्महत्या", r"फांसी", r"phansi",
    r"debt distress", r"कर्ज", r"accident", r"दुर्घटना",
    r"crop failure shock", r"हताश", r"निराश"
]

def load_contacts():
    """Load contacts from local JSON file. If file doesn't exist, trigger bootstrap."""
    if not os.path.exists(CONTACTS_FILE):
        return bootstrap_contacts()
        
    try:
        with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[contacts.py] Error loading contacts: {e}")
        return SEED_CONTACTS

def bootstrap_contacts():
    """
    Performs first-time internet search to fetch/update local contacts,
    saves them to contacts.json, and fallback to seed list.
    """
    os.makedirs(CONTACTS_DIR, exist_ok=True)
    contacts = list(SEED_CONTACTS)
    
    print("[contacts.py] Performing first-run internet search to update contacts...")
    try:
        import requests
        # Query DuckDuckGo HTML search for public agricultural contact updates in Kanpur Dehat
        query = "Kanpur Dehat agricultural officer contact phone directory"
        url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.0.0 Safari/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            html_content = response.text
            # Parse links and phone numbers from snippets
            # We look for matches of mobile/landline formats like 94544XXXXX or 78398XXXXX or 05111-XXXXXX
            phone_matches = re.findall(r"(\b[789]\d{9}\b|\b0\d{3,4}-\d{6,7}\b)", html_content)
            
            # Extract unique numbers that are not already in the seed list
            existing_numbers = {c["phone"].replace(" ", "").replace("+91", "") for c in SEED_CONTACTS}
            new_numbers = []
            
            for num in phone_matches:
                cleaned_num = num.replace("-", "").replace(" ", "")
                if cleaned_num not in existing_numbers and cleaned_num not in new_numbers:
                    new_numbers.append(num)
            
            # If we found any new numbers, add them as a general queried contact update
            if new_numbers:
                print(f"[contacts.py] Found {len(new_numbers)} new numbers online!")
                for i, num in enumerate(new_numbers[:4]):  # Cap at 4 additional numbers
                    contacts.append({
                        "name": f"Queried Agri Hotline {i+1} (सत्यापित करें)",
                        "role": "Discovered during first-run bootstrap search",
                        "phone": f"+91 {num}",
                        "email": "N/A"
                    })
    except Exception as e:
        print(f"[contacts.py] Bootstrap search encountered an issue: {e}. Using pre-loaded seed contacts.")

    # Save to contacts.json for future offline operations
    try:
        with open(CONTACTS_FILE, "w", encoding="utf-8") as f:
            json.dump(contacts, f, indent=4, ensure_ascii=False)
        print(f"[contacts.py] Saved contacts to {CONTACTS_FILE} for offline use.")
    except Exception as e:
        print(f"[contacts.py] Error writing contacts file: {e}")

    return contacts

def check_emergency_query(query_text):
    """
    Checks if a query contains safety/distress keywords.
    Returns (is_emergency, message)
    """
    query_text_lower = query_text.lower()
    for pattern in SAFETY_KEYWORDS:
        if re.search(pattern, query_text_lower):
            warning_msg = (
                "⚠️ **सुरक्षा चेतावनी / SAFETY WARNING:**\n"
                "यह एक अत्यंत संवेदनशील या आपातकालीन स्थिति प्रतीत होती है। कृपया किसी भी गंभीर या तत्काल समस्या के लिए "
                "नीचे दिए गए सरकारी हेल्पलाइन और स्थानीय अधिकारियों के नंबरों पर सीधे संपर्क करें। \n\n"
                "**कृषि संकट हेल्पलाइन (KCC):** [1800-180-1551](tel:18001801551)\n"
                "**जिला कृषि अधिकारी (DAO):** [+91 7839882512](tel:+917839882512)\n"
                "**केवीके वैज्ञानिक (KVK):** [+91 9935796178](tel:+919935796178)\n\n"
                "घबराएं नहीं, मदद उपलब्ध है। स्थानीय विशेषज्ञ आपकी त्वरित सहायता कर सकते हैं।"
            )
            return True, warning_msg
            
    return False, None
