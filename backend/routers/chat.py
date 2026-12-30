import json
import os
import time
import urllib.request
import urllib.error
from typing import Any, Optional
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["Chat"])

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
]


class ChatMessage(BaseModel):
    role: str  # "user" | "bot"
    text: str


class ChatRequest(BaseModel):
    message: str
    context: Optional[dict[str, Any]] = None
    history: list[ChatMessage] = []


def build_fallback_reply(user_msg: str, ctx: Optional[dict[str, Any]]) -> str:
    msg = user_msg.lower()

    if any(k in msg for k in ["why", "flag", "reason", "explain", "entha"]):
        if ctx:
            flags = [f.get("phrase", "") for f in ctx.get("red_flags", [])]
            flag_text = ", ".join(f'"{f}"' for f in flags) if flags else "suspicious language patterns"
            return (
                f"Sentra rated this as **{ctx.get('classification')} ({ctx.get('risk_score')}% risk)** "
                f"under **{ctx.get('scam_type')}**. Key triggers detected: {flag_text}. "
                f"{ctx.get('advice', '')}"
            )
        return "Run a text or screenshot scan first, and I'll break down the exact red flags found in it!"

    if any(k in msg for k in ["click", "link", "open", "apk", "download"]):
        return (
            "If you clicked a suspicious link:\n"
            "1. Close the tab immediately—do NOT enter passwords, OTPs, or UPI PINs.\n"
            "2. If an APK/file downloaded, delete it without installing.\n"
            "3. Turn off internet briefly if anything looks odd, and change passwords if you typed them."
        )

    if any(k in msg for k in ["money", "upi", "paid", "transfer", "bank", "otp", "paisa"]):
        return (
            "Act fast—the first 1–2 hours are critical:\n"
            "1. Call **1930** (National Cyber Crime Helpline) immediately to freeze the transaction.\n"
            "2. File a complaint at **cybercrime.gov.in** with your UTR/transaction ID.\n"
            "3. Call your bank's fraud desk to block your card/UPI if needed."
        )

    if any(k in msg for k in ["report", "1930", "chakshu", "police", "cyber"]):
        return (
            "To report a scam in India:\n"
            "• **Suspicious SMS/WhatsApp/Call (no money lost):** Report on DoT's **Chakshu** portal at `sancharsaathi.gov.in/sfc`.\n"
            "• **Financial fraud / money lost:** Call **1930** or file at `cybercrime.gov.in`."
        )

    return (
        "I'm Sentra's Safety Assistant! You can ask me:\n"
        "• *Why was this message flagged?*\n"
        "• *What if I clicked the link?*\n"
        "• *I sent money via UPI—what do I do?*\n"
        "• *How do I report this scam in India?*"
    )


def call_gemini_api(
    user_msg: str, ctx: Optional[dict[str, Any]], history: list[ChatMessage]
) -> Optional[str]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI API ERROR: GEMINI_API_KEY is missing", flush=True)
        return None

    context_summary = (
        f"Latest scan result: {json.dumps(ctx)}" if ctx else "No scan run yet."
    )
    system_instruction = (
        "You are Sentra Safety Assistant, a concise, helpful cybersecurity assistant for Indian users. "
        "Match the language of ONLY the user's latest message—ignore the language of earlier chat messages or the scanned text. "
        "If the latest message is in English, reply strictly in clear, standard English. "
        "Only reply in Manglish or Malayalam if the user's latest message itself is written in Manglish or Malayalam. "
        "Keep answers under 4 short sentences or bullet points. "
        "Mention India's 1930 helpline or Chakshu (sancharsaathi.gov.in/sfc) when relevant.\n"
        f"{context_summary}"
    )

    contents = []
    for item in history[-6:]:
        role = "model" if item.role == "bot" else "user"
        if not contents and role == "model":
            continue
        if contents and contents[-1]["role"] == role:
            continue
        contents.append({"role": role, "parts": [{"text": item.text}]})

    if contents and contents[-1]["role"] == "user":
        contents[-1]["parts"][0]["text"] = user_msg
    else:
        contents.append({"role": "user", "parts": [{"text": user_msg}]})

    payload = json.dumps({
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": contents,
        "generationConfig": {"maxOutputTokens": 250},
    }).encode("utf-8")

    for model in MODELS:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent"
        )
        for attempt in range(2):
            req = urllib.request.Request(
                url,
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    return data["candidates"][0]["content"]["parts"][0]["text"].strip()
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")
                print(f"GEMINI HTTP ERROR ({model}) {e.code}: {err_body}", flush=True)
                if e.code == 503 and attempt == 0:
                    time.sleep(1.5)
                    continue
                break
            except Exception as e:
                print(f"GEMINI API ERROR ({model}):", repr(e), flush=True)
                break

    return None


@router.post("/chat")
def chat_with_assistant(req: ChatRequest):
    if not req.message.strip():
        return {"reply": "Ask me anything about scam safety or your latest scan!"}

    ai_reply = call_gemini_api(req.message, req.context, req.history)
    if ai_reply:
        return {"reply": ai_reply, "source": "gemini"}

    return {"reply": build_fallback_reply(req.message, req.context), "source": "assistant"}