import re

MANGLISH_MAP = {
    # Money & prizes
    "pnam": "panam",
    "panm": "panam",
    "roopa": "rs",
    "rupa": "rs",
    "rupees": "rs",
    "laksham": "lakh",
    "laksh": "lakh",
    "sammanam": "sammana",
    "sammnam": "sammana",
    "thuka": "amount",
    # Actions & urgency
    "udan": "udane",
    "udne": "udane",
    "cheyuka": "cheyyuka",
    "cheyyu": "cheyyuka",
    "cheyyan": "cheyyuka",
    "cheythal": "cheyyuka",
    "cheythillel": "cheyyuka",
    "kitum": "kittum",
    "kitti": "kittum",
    "kittiyittundu": "kittum",
    "adichu": "adichirikkunnu",
    "adichittundu": "adichirikkunnu",
    "linkl": "linkil",
    "linkyil": "linkil",
    "keruka": "click",
    "keru": "click",
    "ayakkuka": "send",
    "ayaku": "send",
    "parayuka": "share",
    "parayu": "share",
    # Common everyday Manglish variants
    "veettil": "veetil",
    "vitil": "veetil",
    "njan": "njaan",
    "njn": "njaan",
    "innu": "inn",
    "nale": "naale",
    "thanne": "",
    "aanu": "anu",
}

def clean_and_normalize(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    # Mask URLs, phone numbers, and long numeric IDs/account numbers
    text = re.sub(r"(?:https?://|www\.|bit\.ly/|tinyurl\.com/|rb\.gy/|cutt\.ly/)\S+", " __url__ ", text)
    text = re.sub(r"\+?\d[\d\s-]{8,}\d", " __phone__ ", text)
    text = re.sub(r"\b\d{4,}\b", " __num__ ", text)
    text = re.sub(r"[^a-z0-9_\s]", " ", text)
    words = [MANGLISH_MAP.get(w, w) for w in text.split()]
    return " ".join(w for w in words if w)