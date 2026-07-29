"""
DEEKOBBY AI Research Assistant — WhatsApp Bot
Built with Flask + Twilio WhatsApp API (works with Twilio's free WhatsApp Sandbox for testing,
and can graduate to a paid Twilio WhatsApp Business number later).

How it works:
- Twilio forwards each incoming WhatsApp message to this app's /whatsapp webhook as a POST request.
- We track each user's current "mode" (Research / Clinical / Wound Care / Health Promotion) and a short
  rolling chat history, keyed by their phone number, in memory (swap for Redis/DB for production).
- Users switch modes with simple keywords/numbers; anything else is sent to the AI (or Demo Mode).
"""

import os
from collections import defaultdict

from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse

from prompts import MODES, WELCOME_MESSAGE
from llm_client import get_ai_response, is_live_mode_configured

app = Flask(__name__)

MODE_KEYS = list(MODES.keys())
MODE_SHORTCUTS = {
    "1": "Research Assistant", "research": "Research Assistant", "menu1": "Research Assistant",
    "2": "Clinical Education Q&A", "clinical": "Clinical Education Q&A", "education": "Clinical Education Q&A",
    "3": "Wound Care Support", "wound": "Wound Care Support", "woundcare": "Wound Care Support",
    "4": "Health Promotion Content", "promo": "Health Promotion Content", "health": "Health Promotion Content",
}

MAX_HISTORY_TURNS = 6  # keep last N messages (user+assistant) per user to limit token usage

# In-memory session store: { phone_number: {"mode": str, "history": [ {role, content}, ... ]} }
sessions = defaultdict(lambda: {"mode": "Research Assistant", "history": []})


def build_menu_text() -> str:
    lines = ["Please choose a mode by replying with its number:\n"]
    for i, key in enumerate(MODE_KEYS, start=1):
        lines.append(f"{i}. {key} — {MODES[key]['description']}")
    lines.append("\nOr type *menu* anytime to see this again.")
    return "\n".join(lines)


def strip_whatsapp_notice(text: str) -> str:
    """WhatsApp messages should stay reasonably short; trim overly long demo notices if needed."""
    return text


@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    incoming_msg = (request.values.get("Body") or "").strip()
    from_number = request.values.get("From", "unknown")

    session = sessions[from_number]
    resp = MessagingResponse()
    msg = resp.message()

    lowered = incoming_msg.lower()

    # --- Command handling ---
    if lowered in ("hi", "hello", "start", "hey"):
        session["history"] = []
        reply = WELCOME_MESSAGE + "\n\n" + build_menu_text()
        msg.body(reply)
        return str(resp)

    if lowered == "menu":
        msg.body(build_menu_text())
        return str(resp)

    if lowered in MODE_SHORTCUTS:
        new_mode = MODE_SHORTCUTS[lowered]
        session["mode"] = new_mode
        session["history"] = []
        msg.body(
            f"✅ Switched to *{new_mode}* mode.\n{MODES[new_mode]['description']}\n\n"
            "You can now type your question. Type *menu* to switch modes anytime."
        )
        return str(resp)

    if not incoming_msg:
        msg.body("Please send a text message. Type *menu* to see available modes.")
        return str(resp)

    # --- Normal AI turn ---
    mode_name = session["mode"]
    system_prompt = MODES[mode_name]["system_prompt"]

    reply_text = get_ai_response(system_prompt, mode_name, session["history"], incoming_msg)

    # Update rolling history
    session["history"].append({"role": "user", "content": incoming_msg})
    session["history"].append({"role": "assistant", "content": reply_text})
    session["history"] = session["history"][-MAX_HISTORY_TURNS:]

    msg.body(strip_whatsapp_notice(reply_text))
    return str(resp)


@app.route("/", methods=["GET"])
def health_check():
    mode_status = "LIVE AI mode" if is_live_mode_configured() else "Demo mode (no API key set)"
    return (
        f"<h3>DEEKOBBY AI Research Assistant — WhatsApp Bot</h3>"
        f"<p>Status: running ✅ | {mode_status}</p>"
        f"<p>Webhook endpoint: <code>/whatsapp</code> (POST, configure this in Twilio console)</p>"
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
