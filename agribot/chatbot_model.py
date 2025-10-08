import os
import random
from openai import OpenAI
from translator_util import translate_text  # Make sure your translation function exists
from difflib import get_close_matches

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -------------------- Fallback responses -------------------- #
responses = {
    "greeting": [
        "Hello! I'm your agriculture assistant. 🌱 How can I help you today?",
        "Hi there! Ask me anything about farming and crops. 🚜",
        "வணக்கம்! விவசாய உதவிக்கு நான் இங்கே இருக்கிறேன்! 🌾",
        "नमस्ते! मैं आपकी कृषि सहायक हूँ। 🌱",
        "ഹായ്! ഫാം സഹായത്തിന് ഞാൻ ഇവിടെ ഉണ്ടായിരുന്നു. 🌾"
    ],
    "fertilizer": [
        "For better yield, use organic compost and nitrogen-rich fertilizer like urea.",
        "Phosphorus and potassium-based fertilizers help root growth.",
        "உறுப்பிடச்செயலுக்கு நச்சில்லா உரம் பயன்படுத்தவும்.",
        "अच्छी पैदावार के लिए जैविक खाद का प्रयोग करें।",
        "പൊട്ടാസ്യം, ഫോസ്ഫോറസ് ഉൾപ്പെടുന്ന വളങ്ങൾ ഉപയോഗിക്കുക."
    ],
    "pest": [
        "🐛 Neem oil is effective against many pests.",
        "Use biopesticides like Trichoderma for soil-borne diseases.",
        "பூச்சிகளை கட்டுப்படுத்த நீம் எண்ணெய் பயன்படுத்தலாம்.",
        "कीटों को नियंत्रित करने के लिए नीम का तेल इस्तेमाल करें।",
        "കീടങ്ങളെ നിയന്ത്രിക്കാൻ നീം ഓയിൽ ഉപയോഗിക്കാം."
    ],
    "weather": [
        "🌦️ Most crops grow well in moderate sunlight and balanced rainfall.",
        "Rice needs more water and warm weather, wheat prefers cooler climates.",
        "விவசாயத்திற்கு சமமான வெயிலும் மழையும் சிறந்தது.",
        "धान को अधिक पानी और गर्म मौसम चाहिए, गेहूं को ठंडा मौसम पसंद है।",
        "വാസ്തവത്തിൽ ധാന്യങ്ങൾക്ക് സാധാരണ വേനൽസൂര്യവും ശരിയായ മഴയും അനുയോജ്യമാണ്."
    ],
    "soil": [
        "Black soil is best for cotton 🌿.",
        "Alluvial soil is great for rice 🌾.",
        "Red soil is suitable for groundnut and pulses.",
        "கரிமண் பட்டிக்கும், நெல்லுக்கும் சிறந்தது.",
        "साबुत मिट्टी कपास के लिए अच्छी है।",
        "കറുത്ത മണ്ണ് പട്ടിക്കും നരിപ്പനും നല്ലതാണ്."
    ],
    "irrigation": [
        "Drip irrigation conserves water and improves yield.",
        "Sprinkler irrigation works well for vegetables and orchards.",
        "நீர் சேமிப்பிற்காக ட்ரிப் சேந்த வைப்பை பயன்படுத்துங்கள்.",
        "ड्रिप सिंचाई पानी बचाती है और पैदावार बढ़ाती है।",
        "ഡ്രിപ്പ് സിസ്ടം വെള്ളം ലാഭിക്കുന്നു."
    ],
    "harvest": [
        "Harvest crops when grains are golden and dry.",
        "Timing is crucial to avoid pest infestation.",
        "தானியங்கள் பொன்னிறம் பெற்றதும் அறுவடைகொள்ளுங்கள்.",
        "फसल सोने और सूखी होने पर काटें।",
        "ധാന്യങ്ങൾ പൊന്നിറവിട്ട ശേഷം പകരണം."
    ],
    "default": [
        "I'm here to help with farming questions! 🌾",
        "Please provide more details about your crop, soil, or weather.",
        "விவசாய கேள்விகளுக்கு உதவ நான் இங்கு வந்துள்ளேன்!",
        "कृपया अपनी फसल, मिट्टी या मौसम के बारे में अधिक जानकारी दें।",
        "വളങ്ങൾ, വിളകൾ, കാലാവസ്ഥ സംബന്ധിച്ച് കൂടുതൽ വിവരങ്ങൾ നൽകുക."
    ]
}

# -------------------- Keyword lists -------------------- #
keywords = {
    "greeting": ["hello", "hi", "வணக்கம்", "नमस्ते", "ഹായ്"],
    "fertilizer": ["fertilizer", "உரம்", "खाद", "വളം"],
    "pest": ["pest", "insect", "பூச்சி", "பூச்சியை", "कीट", "കീടം", "கட்டுப்படுத்துவது"],
    "weather": ["weather", "climate", "agri", "farming", "வானிலை", "विवसाए", "मौसम", "खेती", "കാലാവസ്ഥ"],
    "soil": ["soil", "மண்", "black soil", "red soil", "fertile soil", "cotton", "sugarcane", "sugar can", "rice", "wheat", "groundnut"],
    "irrigation": ["water", "drip", "sprinkler", "நீர்", "पानी", "വെള്ളം"],
    "harvest": ["harvest", "crop", "collect", "விவசாயம்", "कटाई", "പട്ടിച്ചത്"]
}

# -------------------- Fallback function -------------------- #
def get_fallback_response(user_input: str) -> str:
    text = user_input.lower()
    for intent, words in keywords.items():
        # Partial match
        for word in words:
            if word.lower() in text:
                return random.choice(responses[intent])
        # Fuzzy match
        matches = get_close_matches(text, [w.lower() for w in words], cutoff=0.6)
        if matches:
            return random.choice(responses[intent])
    return random.choice(responses["default"])

# -------------------- Main response function -------------------- #
def get_response(user_input: str, lang: str = "en") -> str:
    """
    1️⃣ Try OpenAI first
    2️⃣ If API fails, fallback to local responses
    3️⃣ Translate into selected language if needed
    """
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",  # Or "gpt-4o", "gpt-3.5-turbo"
            messages=[{"role": "user", "content": user_input}]
        )
        ai_reply = completion.choices[0].message.content.strip()
        return translate_text(ai_reply, lang) if lang != "en" else ai_reply

    except Exception as e:
        print("⚠️ OpenAI API failed:", e)
        fallback_reply = get_fallback_response(user_input)
        return translate_text(fallback_reply, lang) if lang != "en" else fallback_reply
