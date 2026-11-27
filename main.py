import re
import joblib
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from train_model import clean_and_normalize

app = FastAPI(title="Sentra Sample API")

vectorizer = joblib.load("vectorizer.joblib")
model = joblib.load("model.joblib")

class MessageRequest(BaseModel):
    message: str

# Rule-based signals for scam type, highlighting, and link checks
SCAM_PATTERNS = {
    "KYC / Bank Fraud": ["kyc", "pan card", "account block", "account will be", "suspended", "freeze", "atm card", "upi", "yono", "netbanking", "otp", "sbi", "hdfc"],
    "Lottery / Prize Scam": ["lottery", "won", "winner", "prize", "lucky draw", "congratulations", "abhinandanangal", "sammana", "adichirikkunnu", "claim", "free iphone"],
    "Fake Job Offer": ["part-time", "part time", "work from home", "earn rs", "daily salary", "telegram", "sampadikkam", "joli", "veetil irunnu", "veettil irunnu", "hiring"],
    "Parcel / Delivery Scam": ["parcel", "courier", "customs", "delivery failed", "india post", "fedex", "bluedart", "dtdc", "redelivery", "incomplete address", "pidichuvachirikkunnu"],
}

URGENCY_AND_MONEY_TRIGGERS = [
    "urgent", "immediately", "udan", "udane", "today", "24 hours", "2 hours", "blocked", "suspended",
    "police case", "arrest", "processing fee", "registration fee", "pay rs", "panam", "roopa",
    "click here", "linkil", "otp", "share cheyyuka", "free", "guaranteed", "limited slots"
]

SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy", "cutt.ly")
SUSPICIOUS_TLDS = (".xyz", ".top", ".click", ".buzz", ".info")

def check_links(text: str):
    urls = re.findall(r"(?:https?://|www\.|bit\.ly/|tinyurl\.com/)\S+", text, flags=re.IGNORECASE)
    findings = []
    for url in urls:
        u_lower = url.lower()
        reasons = []
        if any(s in u_lower for s in SHORTENERS):
            reasons.append("Shortened link hides the real destination")
        if any(tld in u_lower for tld in SUSPICIOUS_TLDS):
            reasons.append("Uses a high-risk domain extension")
        if any(k in u_lower for k in ["kyc", "verify", "bank", "prize", "parcel", "sbi", "hdfc", "pay"]):
            reasons.append("Looks like an impersonation / phishing URL")
        if not reasons:
            reasons.append("External link found — verify domain before clicking")
        findings.append({"url": url, "reasons": reasons, "high_risk": len(reasons) > 1 or "Shortened" in reasons[0]})
    return findings

def detect_scam_type(text_lower: str):
    best_type, max_hits = "General Scam", 0
    for scam_type, keywords in SCAM_PATTERNS.items():
        hits = sum(1 for kw in keywords if kw in text_lower)
        if hits > max_hits:
            max_hits = hits
            best_type = scam_type
    return best_type if max_hits > 0 else "General Scam"

def find_flagged_phrases(text: str):
    text_lower = text.lower()
    flagged = []
    all_triggers = set(URGENCY_AND_MONEY_TRIGGERS)
    for kws in SCAM_PATTERNS.values():
        all_triggers.update(kws)

    for phrase in sorted(all_triggers, key=len, reverse=True):
        if re.search(r"\b" + re.escape(phrase) + r"\b", text_lower):
            flagged.append(phrase)
    return flagged[:8]

@app.get("/")
def serve_demo():
    return FileResponse("index.html")

@app.post("/predict")
def predict_message(req: MessageRequest):
    raw_text = req.message.strip()
    if not raw_text:
        return {"error": "Please enter a message."}

    cleaned = clean_and_normalize(raw_text)
    vec = vectorizer.transform([cleaned])
    ml_prob = float(model.predict_proba(vec)[0][1])

    links = check_links(raw_text)
    flagged_phrases = find_flagged_phrases(raw_text)

    # Combine ML probability with rule-based signals for a balanced risk score
    rule_boost = 0.0
    if any(l["high_risk"] for l in links):
        rule_boost += 0.20
    if len(flagged_phrases) >= 2:
        rule_boost += 0.12

    risk_score = int(min(99, max(1, round((ml_prob * 0.85 + rule_boost) * 100))))

    if risk_score >= 65:
        label = "Scam"
        scam_type = detect_scam_type(raw_text.lower())
        explanation = f"High scam risk detected. This message matches patterns of a {scam_type} and uses risky triggers ({', '.join(flagged_phrases[:4]) or 'suspicious wording'})."
        advice = "Do NOT click any links, do NOT share OTPs or bank details, and block/report the sender."
    elif risk_score >= 35:
        label = "Suspicious"
        scam_type = detect_scam_type(raw_text.lower())
        explanation = "This message contains warning signs commonly seen in scam attempts, such as links, urgency, or payment prompts."
        advice = "Verify independently through the official app or website before taking any action."
    else:
        label = "Safe"
        scam_type = "None"
        explanation = "No strong scam indicators, suspicious links, or high-risk urgency patterns were detected."
        advice = "Looks normal, though you should still avoid sharing sensitive personal details with unknown senders."

    return {
        "classification": label,
        "risk_score": risk_score,
        "scam_type": scam_type,
        "flagged_phrases": flagged_phrases,
        "links": links,
        "explanation": explanation,
        "advice": advice,
    }