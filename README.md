# DEEKOBBY AI Research Assistant — Prototype

![DEEKOBBY AI Logo](branding/deekobby_logo.png)

A specialised AI agent to support **nurses, researchers, and students in Ghana and beyond**, with four modes:

- 🔬 **Research Assistant** — literature review help, research design, citations, statistics guidance
- 🩺 **Clinical Education Q&A** — concept explanations, quizzes/flashcards
- 🩹 **Wound Care Support** — educational wound classification & care principles (not diagnostic)
- 📢 **Health Promotion Content** — community health messaging drafts

See `../docs/DEEKOBBY_AI_Project_Plan.md` for the full project plan, roadmap, and architecture notes.

## Quick Start (Demo Mode — no API key needed)

```bash
cd app
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501). The app works immediately in **Demo Mode**,
giving templated structured guidance so you can test the UI/UX and flow before connecting a real AI model.

## Enabling Full AI Responses

1. Copy the example env file:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and set:
   ```
   OPENAI_API_KEY=sk-...your-key...
   ```
   (Any OpenAI-compatible provider works — set `OPENAI_BASE_URL` too if using a non-OpenAI endpoint.)
3. Re-run:
   ```bash
   streamlit run app.py
   ```
   The sidebar will show "✅ Live AI mode active" once a key is detected.

## Project Structure

```
deekobby-ai/
├── app/                    # Web chat app (Streamlit)
│   ├── app.py              # Streamlit UI + chat flow
│   ├── prompts.py          # Mode definitions & system prompts
│   ├── llm_client.py       # LLM abstraction (live API + offline demo fallback)
│   ├── requirements.txt
│   └── .env.example
├── whatsapp_bot/           # WhatsApp bot (Flask + Twilio) — see whatsapp_bot/README.md
│   ├── bot.py
│   ├── prompts.py
│   ├── llm_client.py
│   ├── requirements.txt
│   └── .env.example
├── branding/
│   └── deekobby_logo.png   # Logo/brand mark
└── docs/
    └── DEEKOBBY_AI_Project_Plan.md   # Full plan: vision, roadmap, architecture, safety notes
```

## WhatsApp Bot

A parallel interface to the web app, letting users chat with DEEKOBBY AI directly on WhatsApp — ideal for
reach and low data costs in Ghana. Same modes, prompts, and safety guardrails as the web app.
See **`whatsapp_bot/README.md`** for full setup (Twilio Sandbox for testing → real WhatsApp Business number
for production). It's been tested end-to-end locally (webhook responds correctly to welcome, mode-switch,
and mode-specific queries).

## Safety Notes (Important)

- This is an **educational/research support tool**, not a diagnostic or prescribing tool.
- **Do not enter identifiable patient information** into the chat.
- Wound care and clinical education outputs are general guidance only — always follow your facility's
  official protocols and consult a qualified/supervising clinician for real patient care decisions.
- The app is labelled **Beta**; verify any specific facts, statistics, or citations against authoritative
  primary sources before relying on them academically or clinically.

## Deploying Beyond Your Machine

📘 **See [`DEPLOYMENT.md`](DEPLOYMENT.md) for a complete step-by-step guide** covering:
1. Getting an OpenAI API key
2. Creating a GitHub account and pushing this code
3. Deploying both the web app and WhatsApp bot on **Render** (one click via the included `render.yaml`
   blueprint — free tier)
4. Connecting the deployed WhatsApp bot to Twilio

Other options if you prefer a different host later:
- **Streamlit Community Cloud** (free, web app only) — push to GitHub, connect it, set `OPENAI_API_KEY`
  as a secret, deploy.
- **Railway** — same idea as Render; import the repo, set the start command per service
  (`streamlit run app.py --server.port $PORT --server.address 0.0.0.0` for the web app,
  `gunicorn bot:app` for the WhatsApp bot), add `OPENAI_API_KEY` as an environment variable.

## Next Steps (see full plan for details)

1. Decide on Phase 2 priorities — WhatsApp bot access is recommended as high-impact for reach in Ghana.
2. Add document upload + summarization (for literature review support).
3. Build a curated knowledge base (Ghana MoH/GHS guidelines, WHO wound care protocols) for RAG-grounded
   accuracy in wound care and clinical content.
4. Pilot with a small group (e.g., one nursing training college class) and gather feedback.
