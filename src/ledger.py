import os
import json
import csv
import pandas as pd
from datetime import datetime

DATA_DIR = os.path.dirname(os.path.abspath(__file__)) + "/data"
LEDGER_FILE = DATA_DIR + "/ledger.csv"

# System prompt for LLM parsing of natural language transactions
PARSING_SYSTEM_PROMPT = (
    "You are a precise data extractor. Your task is to extract financial transaction details from "
    "the farmer's text and return them in EXACTLY the following JSON format. Do not return any other text, "
    "explanation, or markdown blocks. Just the raw JSON.\n\n"
    "JSON Format:\n"
    "{\n"
    "  \"date\": \"string (e.g., today, yesterday, 5 June)\",\n"
    "  \"item\": \"string (e.g., wheat, potato, urea)\",\n"
    "  \"qty\": \"string (e.g., 40kg, 2 bags, 1 unit)\",\n"
    "  \"price\": \"integer (only numbers, e.g. 1200)\",\n"
    "  \"type\": \"string (must be either 'sale' or 'purchase')\"\n"
    "}\n\n"
    "Examples:\n"
    "1. Input: \"sold 40kg wheat for 1200 rupees today\"\n"
    "   Output: {\"date\": \"today\", \"item\": \"wheat\", \"qty\": \"40kg\", \"price\": 1200, \"type\": \"sale\"}\n"
    "2. Input: \"आज मैंने 500 रुपये का यूरिया खरीदा\"\n"
    "   Output: {\"date\": \"today\", \"item\": \"urea\", \"qty\": \"1 unit\", \"price\": 500, \"type\": \"purchase\"}\n"
    "3. Input: \"कल 6000 रुपये का आलू बेचा\"\n"
    "   Output: {\"date\": \"yesterday\", \"item\": \"potato\", \"qty\": \"1 unit\", \"price\": 6000, \"type\": \"sale\"}\n"
)

def init_ledger():
    """Create ledger file with headers if it doesn't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Item (सामग्री)", "Quantity (मात्रा)", "Price (मूल्य)", "Type (प्रकार)", "Timestamp"])
        print(f"[ledger.py] Initialized new ledger CSV at {LEDGER_FILE}")

def parse_transaction(text, generate_fn):
    """
    Calls the LLM generation function to parse transaction details.
    Returns a dictionary of parsed details.
    """
    prompt = f"Extract details from this text: \"{text}\""
    response = generate_fn(prompt, system=PARSING_SYSTEM_PROMPT, stream=False)
    
    # Clean up output from any markdown code block wraps
    cleaned = response.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()
    
    # Look for JSON boundaries if there is wrapping text
    json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if json_match:
        cleaned = json_match.group(0)
        
    try:
        data = json.loads(cleaned)
        # Ensure price is a clean integer
        if "price" in data:
            price_str = str(data["price"]).replace(",", "").strip()
            # Extract digits only
            digits = "".join(filter(str.isdigit, price_str))
            data["price"] = int(digits) if digits else 0
        return data
    except Exception as e:
        print(f"[ledger.py] Error parsing JSON from LLM response: {e}. Raw response: {response}")
        # Fallback to empty details
        return {
            "date": "today",
            "item": "",
            "qty": "",
            "price": 0,
            "type": "sale"
        }

def add_entry(date, item, qty, price, trans_type):
    """Append a transaction entry to the CSV file."""
    init_ledger()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Translate types for display readability
    type_display = "Sale (बिक्री)" if trans_type == "sale" else "Purchase (खरीद)"
    
    try:
        with open(LEDGER_FILE, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([date, item, qty, price, type_display, timestamp])
        return True
    except Exception as e:
        print(f"[ledger.py] Error adding entry to ledger: {e}")
        return False

def get_ledger_data():
    """Read ledger and return (dataframe, summary_dict)"""
    init_ledger()
    try:
        df = pd.read_csv(LEDGER_FILE)
        if df.empty:
            return df, {"income": 0, "expense": 0, "balance": 0}
            
        # Compute summary metrics
        income = 0
        expense = 0
        
        for idx, row in df.iterrows():
            try:
                price = float(row["Price (मूल्य)"])
                t_type = str(row["Type (प्रकार)"]).lower()
                if "sale" in t_type or "बिक्री" in t_type:
                    income += price
                else:
                    expense += price
            except:
                pass
                
        summary = {
            "income": int(income),
            "expense": int(expense),
            "balance": int(income - expense)
        }
        
        # Sort by timestamp descending to show newest first
        if "Timestamp" in df.columns:
            df = df.sort_values(by="Timestamp", ascending=False)
            
        return df, summary
    except Exception as e:
        print(f"[ledger.py] Error reading ledger: {e}")
        return pd.DataFrame(), {"income": 0, "expense": 0, "balance": 0}

import re
