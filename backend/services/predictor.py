import os
import sys
import joblib

# Allow importing clean_and_normalize from ml/normalize.py
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ML_DIR = os.path.join(ROOT_DIR, "ml")
if ML_DIR not in sys.path:
    sys.path.append(ML_DIR)

from normalize import clean_and_normalize  # noqa: E402

MODEL_PATH = os.path.join(ML_DIR, "artifacts", "model.joblib")
VECTORIZER_PATH = os.path.join(ML_DIR, "artifacts", "vectorizer.joblib")

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

CATEGORY_KEYWORDS = {
    "KYC / Bank Fraud": ["kyc", "bank", "sbi", "hdfc", "icici", "upi", "otp", "pan", "atm", "account", "block", "freeze", "suspend"],
    "Lottery / Prize": ["lottery", "prize", "winner", "won", "sammana", "lucky", "draw", "iphone", "bumper", "claim", "lakh"],
    "Fake Job Offer": ["job", "joli", "hiring", "work from home", "part time", "telegram", "salary", "data entry", "earn", "sampadikkam"],
    "Parcel / Delivery": ["parcel", "courier", "customs", "fedex", "india post", "bluedart", "dtdc", "dhl", "delivery", "package"],
}

def detect_scam_type(text: str) -> str:
    lowered = text.lower()
    best_cat, best_hits = "General Scam", 0
    for cat, keywords in CATEGORY_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in lowered)
        if hits > best_hits:
            best_cat, best_hits = cat, hits
    return best_cat

def predict_message(text: str) -> dict:
    cleaned = clean_and_normalize(text)
    vec = vectorizer.transform([cleaned])
    prob_scam = float(model.predict_proba(vec)[0][1])
    risk_score = round(prob_scam * 100, 1)

    if risk_score >= 70:
        classification = "Scam"
        scam_type = detect_scam_type(text)
        advice = "High risk: Do not click links, do not share OTPs or PINs, and block the sender."
    elif risk_score >= 40:
        classification = "Suspicious"
        scam_type = detect_scam_type(text)
        advice = "Be cautious: Verify this message through official channels before taking action."
    else:
        classification = "Safe"
        scam_type = "None"
        advice = "This message appears safe, though you should always stay alert with unknown senders."

    return {
        "classification": classification,
        "risk_score": risk_score,
        "scam_type": scam_type,
        "advice": advice,
    }