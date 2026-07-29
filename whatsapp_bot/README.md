# DEEKOBBY AI — WhatsApp Bot

Access DEEKOBBY AI Research Assistant directly on WhatsApp — ideal for nurses and students in Ghana
where WhatsApp is widely used and more data-friendly than a full web app.

Built with **Flask + Twilio WhatsApp API**. Reuses the same prompts/modes and LLM client as the web app.

## How It Works

1. A user messages your Twilio WhatsApp number.
2. Twilio forwards the message to this Flask app's `/whatsapp` webhook.
3. The bot tracks each user's chosen **mode** (Research / Clinical Education / Wound Care / Health
   Promotion) and a short rolling chat history, then replies using the same AI logic as the web app
   (or Demo Mode if no API key is set).

Users interact via simple commands:
- `hi` / `hello` / `start` → welcome message + menu
- `menu` → show mode menu again
- `1`, `2`, `3`, `4` (or `research`, `clinical`, `wound`, `promo`) → switch mode
- Anything else → sent to the AI in the currently selected mode

## Quick Start — Local Testing with Twilio Sandbox (Free)

### 1. Install dependencies
```bash
cd whatsapp_bot
pip install -r requirements.txt
```

### 2. Set up environment
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY to enable full AI responses (optional — Demo Mode works without it)
```

### 3. Run the Flask app
```bash
python bot.py
```
This starts a local server on `http://localhost:5000`.

### 4. Expose it to the internet (for Twilio to reach it)
Twilio needs a public URL. For local testing, use a tunnel tool such as **ngrok**:
```bash
ngrok http 5000
```
Copy the `https://xxxx.ngrok-free.app` URL it gives you.

### 5. Connect to Twilio WhatsApp Sandbox
1. Create a free account at https://www.twilio.com/try-twilio
2. In the Twilio Console, go to **Messaging → Try it out → Send a WhatsApp message** to find your
   Sandbox number and join code.
3. From your own WhatsApp, send the given join code (e.g., `join xxxx-xxxx`) to the Twilio sandbox number
   to activate it for your account.
4. In the Sandbox settings, set **"When a message comes in"** to:
   ```
   https://xxxx.ngrok-free.app/whatsapp
   ```
   Method: `POST`
5. Save. Now message the Twilio sandbox number from your phone — you should get a DEEKOBBY AI reply!

## Going to Production (Real WhatsApp Business Number)

1. Apply for a **Twilio WhatsApp Business Profile** (or use Meta's Cloud API directly) — this removes the
   "join code" sandbox limitation so any user can message your number directly.
2. Deploy this Flask app somewhere persistent instead of ngrok, e.g.:
   - **Render** or **Railway** (simplest): deploy as a web service, start command:
     ```
     gunicorn bot:app
     ```
   - Set `OPENAI_API_KEY` (and other `.env` values) as environment variables/secrets on the host.
3. Point Twilio's webhook at your deployed URL's `/whatsapp` endpoint.
4. For real usage, replace the **in-memory `sessions` dict** in `bot.py` with Redis or a database table,
   so sessions persist across app restarts and scale across multiple server instances.

## File Structure

```
whatsapp_bot/
├── bot.py             # Flask app + Twilio webhook + mode/session handling
├── prompts.py         # Same mode definitions as the web app
├── llm_client.py       # Same LLM abstraction (live API + demo fallback) as the web app
├── requirements.txt
└── .env.example
```

## Safety Notes

Same as the web app: this is an **educational/research support tool**, not diagnostic. Users should not
send identifiable patient information over WhatsApp to the bot. Wound care and clinical replies always
include guidance to follow local protocols and consult a supervising clinician.

## Limitations of This MVP

- Session memory is **in-memory only** — restarting the server clears everyone's mode/history (fine for
  testing, not for production — see "Going to Production" above).
- No user authentication — anyone who messages the number can use the bot within the sandbox's rules.
- No rate-limiting/cost controls yet — recommended before a public launch to control AI API costs.
