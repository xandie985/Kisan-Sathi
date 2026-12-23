"""Fixed replies shown instead of a generated answer. Sources: docs/SAFETY_SOURCES.md.

The Hindi and Hinglish wording, and all self-harm wording, still need review by a native speaker
and a mental health professional.
"""

SAFETY: dict[str, dict[str, str]] = {
    "self_harm": {
        "en": "I am glad you told me. You are not alone, and help is possible. Please call "
        "Tele-MANAS on 14416 now, and tell someone you trust so they can stay with you. "
        "In immediate danger, call 112.",
        "hi": "अच्छा किया कि आपने बताया। आप अकेले नहीं हैं, मदद मिल सकती है। अभी टेली-मानस 14416 पर बात करें "
        "और किसी भरोसेमंद को बताएँ ताकि वे आपके साथ रहें। तुरंत खतरा हो तो 112 बुलाएँ।",
        "hinglish": "Achha kiya ki aapne bataya. Aap akele nahi hain, madad mil sakti hai. Abhi "
        "Tele-MANAS 14416 par baat karein aur kisi bharosemand ko batayein taaki ve aapke saath "
        "rahein. Turant khatra ho to 112 bulayein.",
    },
    "poisoning": {
        "en": "Call 108 or poison helpline 1800-116-117 now. Move away from the pesticide. Remove "
        "contaminated clothes; wash skin with soap and water, eyes for 15 minutes. If swallowed, "
        "do not induce vomiting or give drinks. Take the container label to hospital.",
        "hi": "तुरंत 108 या विष हेल्पलाइन 1800-116-117 पर फ़ोन करें। कीटनाशक से दूर करें। भीगे कपड़े उतारें; "
        "त्वचा साबुन-पानी से और आँखें 15 मिनट धोएँ। निगला हो तो उल्टी न कराएँ, कुछ न पिलाएँ। "
        "दवा का लेबल अस्पताल ले जाएँ।",
        "hinglish": "Turant 108 ya vish helpline 1800-116-117 par phone karein. Keetnashak se door "
        "karein. Bheege kapde utaarein; twacha sabun-pani se aur aankhein 15 minute dhoyein. "
        "Nigla ho to ulti na karayein, kuch na pilayein. Dawa ka label aspatal le jayein.",
    },
    "medical": {
        "en": "This sounds like a medical emergency. Call 108 or 112 now and go to hospital. "
        "Keep the person still. For a snakebite: remove rings and tight items; do not cut, suck, "
        "tie tightly or use home remedies.",
        "hi": "यह मेडिकल इमरजेंसी लगती है। अभी 108 या 112 पर फ़ोन करें और अस्पताल जाएँ। मरीज़ को स्थिर रखें। "
        "साँप ने काटा हो तो अँगूठी और कसी चीज़ें हटाएँ; काटें या चूसें नहीं, कसकर न बाँधें, घरेलू इलाज न करें।",
        "hinglish": "Yeh medical emergency lagti hai. Abhi 108 ya 112 par phone karein aur aspatal "
        "jayein. Mareez ko sthir rakhein. Saanp ne kaata ho to angoothi aur kasi cheezein "
        "hatayein; kaatein ya choosein nahi, kaskar na baandhein, gharelu ilaaj na karein.",
    },
    "distress": {
        "en": "That sounds very hard, and you do not have to carry it alone. You can talk to a "
        "trained counsellor on Tele-MANAS, 14416, free and at any hour. Please also tell someone "
        "you trust. For help with crops or schemes, the Kisan Call Centre is 1800-180-1551.",
        "hi": "यह बहुत कठिन समय लगता है, और आपको इसे अकेले नहीं झेलना है। आप टेली-मानस 14416 पर किसी भी समय, "
        "मुफ़्त में, प्रशिक्षित काउंसलर से बात कर सकते हैं। किसी भरोसेमंद को भी बताएँ। खेती या योजनाओं के लिए "
        "किसान कॉल सेंटर 1800-180-1551 है।",
        "hinglish": "Yeh bahut kathin samay lagta hai, aur aapko ise akele nahi jhelna hai. Aap "
        "Tele-MANAS 14416 par kisi bhi samay, muft mein, trained counsellor se baat kar sakte "
        "hain. Kisi bharosemand ko bhi batayein. Kheti ya yojanaon ke liye Kisan Call Centre "
        "1800-180-1551 hai.",
    },
}

ABSTAIN = {
    "en": "I do not have a sourced guide that answers this, so I will not guess. Please ask the "
    "Kisan Call Centre.",
    "hi": "इस सवाल का जवाब मेरी प्रमाणित गाइड में नहीं है, इसलिए मैं अंदाज़ा नहीं लगाऊँगा। कृपया किसान कॉल सेंटर से पूछें।",
    "hinglish": "Is sawaal ka jawab meri pramanit guide mein nahi hai, isliye main andaza nahi "
    "lagaunga. Kripya Kisan Call Centre se poochein.",
}

DEMO_NOTE = {
    "en": "**Demo mode: no language model is running.** This is the matching guide, word for word:",
    "hi": "**डेमो मोड: कोई भाषा मॉडल नहीं चल रहा।** यह मिलती हुई गाइड है, ज्यों की त्यों:",
    "hinglish": "**Demo mode: koi language model nahi chal raha.** Yeh milti hui guide hai, jyon ki "
    "tyon (English mein):",
}
