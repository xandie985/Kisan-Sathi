import sys
import os

# Append project root to sys.path to enable src imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.llm as llm
import src.contacts as contacts
import src.ledger as ledger

def test_llm_mock():
    print("[TEST] Testing mock LLM backend...")
    stream = llm.generate_mock("पीलापन रोग के बारे में बताएं")
    response = ""
    for chunk in stream:
        response = chunk
    
    assert "पीलापन" in response or "Nitrogen" in response
    print("[PASS] Mock LLM backend passed!")

def test_emergency_router():
    print("[TEST] Testing emergency safety keywords router...")
    # Trigger query
    is_emergency, warning = contacts.check_emergency_query("मुझे यूरिया कीटनाशक जहर चढ़ गया है")
    assert is_emergency is True
    assert "सुरक्षा चेतावनी" in warning or "SAFETY WARNING" in warning
    
    # Safe query
    is_emergency, warning = contacts.check_emergency_query("गेहूं में पानी कब डालना है")
    assert is_emergency is False
    assert warning is None
    print("[PASS] Emergency safety keyword router passed!")

def test_ledger_parser():
    print("[TEST] Testing ledger parser and JSON extraction...")
    # We write a mock prompt runner since the user selected starting without models/RAG first
    # This mock runner matches the expected mock JSON output inside ledger.py/llm.py
    def mock_generate_fn(prompt, system="", stream=False):
        return '{"date": "today", "item": "Wheat (गेहूं)", "qty": "40 kg", "price": 1200, "type": "sale"}'
        
    parsed = ledger.parse_transaction("मैंने आज 1200 रुपये में 40 किलो गेहूं बेचा", mock_generate_fn)
    assert parsed.get("date") == "today"
    assert "Wheat" in parsed.get("item")
    assert parsed.get("price") == 1200
    assert parsed.get("type") == "sale"
    print("[PASS] Ledger transaction parser passed!")

if __name__ == "__main__":
    print("--- Running Kisan-Sathi Core Verification ---")
    try:
        test_llm_mock()
        test_emergency_router()
        test_ledger_parser()
        print("[SUCCESS] ALL TESTS PASSED SUCCESSFULLY!")
    except AssertionError as e:
        print(f"[FAIL] TEST FAILED: {e}")
        sys.exit(1)
