import re

RED_FLAG_PATTERNS = [
    # Urgency & Threats (English + Manglish)
    (r"\b(urgent|immediately|24\s*hours?|24\s*manikkoor\w*|udane|ipp[o0]l\s*thanne)\b", "Artificial Urgency"),
    (r"\b(block\w*|suspend\w*|deactivat\w*|freeze|account\s*close)\b", "Account Threat"),
    # Financial / KYC / OTP
    (r"\b(otp|pin|cvv|password|mpin)\b", "Credential / OTP Request"),
    (r"\b(kyc|pan\s*card|aadhaar|aadhar|upi|bank\s*account)\b", "Financial / KYC Lure"),
    # Job / Lottery / Prize
    (r"\b(part[\s-]*time|work\s*from\s*home|earn\s*rs\.?\s*\d+|daily\s*income|telegram)\b", "Job / Easy Money Lure"),
    (r"\b(lottery|winner|won\s*rs|prize|cashback|claim\s*now|free\s*gift)\b", "Prize / Lottery Bait"),
    # Action Prompts
    (r"\b(click\s*here|click\s*the\s*link|update\s*cheyy\w*|share\s*cheyy\w*|verify\s*now)\b", "Action Pressure"),
]

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy",
    "cutt.ly", "ow.ly", "is.gd", "shorturl.at", "tiny.cc"
}

SUSPICIOUS_TLDS = (".xyz", ".top", ".click", ".tk", ".buzz", ".gq", ".ml", ".cf")

URL_REGEX = re.compile(
    r"(https?://[^\s]+|www\.[^\s]+|\b(?:bit\.ly|tinyurl\.com|t\.co|rb\.gy|cutt\.ly|shorturl\.at)/[^\s]+)",
    re.IGNORECASE,
)


def extract_red_flags(text: str) -> list[dict]:
    flags = []
    seen = set()
    for pattern, reason in RED_FLAG_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            phrase = match.group(0).strip()
            key = phrase.lower()
            if key not in seen:
                seen.add(key)
                flags.append({"phrase": phrase, "reason": reason})
    return flags


def inspect_urls(text: str) -> list[dict]:
    results = []
    seen = set()
    for match in URL_REGEX.finditer(text):
        raw_url = match.group(0).rstrip(".,!?;:)")
        if raw_url.lower() in seen:
            continue
        seen.add(raw_url.lower())

        clean = re.sub(r"^https?://", "", raw_url, flags=re.IGNORECASE)
        domain = clean.split("/")[0].lower()

        warnings = []
        if any(domain == s or domain.endswith("." + s) for s in SHORTENERS):
            warnings.append("URL Shortener (hides real destination)")
        if raw_url.lower().startswith("http://"):
            warnings.append("Unencrypted HTTP link")
        if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", domain):
            warnings.append("Raw IP address instead of domain")
        if domain.endswith(SUSPICIOUS_TLDS):
            warnings.append("High-risk domain extension")

        risk = "High" if warnings else "Caution"
        results.append({
            "url": raw_url,
            "domain": domain,
            "risk": risk,
            "warnings": warnings or ["External link — verify domain before clicking"],
        })
    return results


def analyze_explanations(text: str) -> dict:
    return {
        "red_flags": extract_red_flags(text),
        "urls": inspect_urls(text),
    }