# DEEKOBBY AI Research Assistant — Project Plan

## 1. Vision
DEEKOBBY AI Research Assistant is a specialised AI agent designed to support **nurses, nursing/health-science researchers, and students in Ghana and beyond**. Version 1 focuses on research assistance, with an architecture designed to expand into clinical education, wound care decision-support, and health promotion content generation without a rebuild.

## 2. Target Users
- **Nursing/midwifery students** — assignments, revision, understanding concepts, exam prep.
- **Practising nurses & clinicians** — quick evidence lookups, wound care protocols, patient education material.
- **Academic researchers/lecturers** — literature review support, methodology/statistics guidance, citation formatting.
- **Public health workers/NGOs** (future) — health promotion content generation for community outreach.

## 3. Core Modules

### Phase 1 (MVP — built in this session)
1. **Research Assistant Mode**
   - Explains research concepts (study designs, sampling, validity, ethics).
   - Helps structure literature reviews, research questions (PICO/PEO), and proposals.
   - Citation formatting help (APA 7, Vancouver — common in health sciences).
   - Basic statistics guidance (choosing tests, interpreting p-values, etc.) — *educational, not a replacement for a statistician*.
2. **Clinical Education Q&A Mode**
   - Answers nursing/clinical concept questions in plain, structured language.
   - Generates quiz/flashcard-style questions for self-study.
3. **Wound Care Support Mode**
   - Structured, guideline-informed educational support: wound classification frameworks (e.g., pressure injury staging), dressing selection principles, general care considerations.
   - **Strict safety framing**: educational/decision-support only, always defers to local clinical protocols and a qualified clinician for actual patient management.
4. **Health Promotion Content Generator Mode**
   - Drafts community health messages, posters/talking points, and social media copy on health topics (e.g., malaria prevention, hand hygiene, maternal health) — tone/literacy level adjustable, can be localized to Ghanaian context.

### Phase 2 (Roadmap)
- Document upload & summarization (PDFs of journal articles, guidelines).
- Reference manager integration / auto-generated bibliography export (.docx/.bib).
- WhatsApp bot interface (high relevance for reach & low-data-cost access in Ghana).
- Multi-language support (English + local languages: Twi, Ga, Ewe, Hausa) for health promotion content.
- User accounts, saved chat history/projects, institution-level dashboards (for training colleges).

### Phase 3 (Scale)
- Fine-tuned/RAG system over a curated corpus of Ghana MoH / WHO guidelines, nursing curricula, and open-access journals for higher factual accuracy.
- Offline-first / low-bandwidth mode.
- Partnerships with nursing training colleges, GHS (Ghana Health Service), or universities for pilot deployment.

## 4. Architecture (MVP)

```
┌─────────────────────────┐
│   Streamlit Web Chat UI │  ← user selects a Mode (Research / Clinical Ed / Wound Care / Health Promo)
└────────────┬─────────────┘
             │
   ┌─────────▼─────────┐
   │  Mode → System     │   Prompt templates per mode (prompts.py)
   │  Prompt Router     │
   └─────────┬─────────┘
             │
   ┌─────────▼─────────┐
   │   LLM Client       │   Pluggable: OpenAI-compatible API (env var key)
   │  (llm_client.py)   │   Falls back to offline "demo mode" if no API key set
   └─────────┬─────────┘
             │
   ┌─────────▼─────────┐
   │  Response + Safety │   Disclaimers auto-appended for clinical/wound-care content
   │  Layer              │
   └─────────────────────┘
```

- **Frontend/Backend combined**: Streamlit (fast to prototype, easy to deploy, no separate frontend needed).
- **LLM layer**: abstracted behind `llm_client.py` so it can point at OpenAI, Azure OpenAI, or any OpenAI-compatible endpoint (e.g., a self-hosted open model) by changing environment variables only — no code changes needed later.
- **Config via `.env`**: API key, model name, temperature.
- **Stateless per session** for MVP (chat history kept in Streamlit session state only); no patient data should ever be entered (explicit warning in UI).

## 5. Tech Stack
| Layer | Choice | Why |
|---|---|---|
| UI | Streamlit | Fast to build, easy for non-developers to run/deploy, good enough for chat UI |
| Language | Python 3.10+ | Ecosystem fit, easy to extend |
| LLM access | OpenAI Python SDK (OpenAI-compatible) | Flexible — swap providers via env vars |
| Packaging | `requirements.txt` + `.env` | Simple deployment (Streamlit Community Cloud, Render, Railway, or a Ghanaian university server) |
| Future: storage | SQLite → Postgres | For chat history/user accounts in Phase 2 |
| Future: RAG | FAISS/Chroma + embeddings | For grounding answers in real guidelines/papers in Phase 3 |

## 6. Safety, Ethics & Compliance Notes
- **Not a diagnostic tool.** All clinical/wound-care outputs carry a visible disclaimer: for education/decision-support only, not a substitute for clinical judgement or local protocol.
- **No PHI/PII collection.** UI explicitly warns users not to paste identifiable patient information.
- **Bias & accuracy**: Phase 3 RAG grounding recommended before any claims of clinical accuracy; MVP should be labelled "Beta — verify critical information."
- **Data residency**: if scaling for GHS or academic partners, consider data storage location and Ghana Data Protection Act (Act 843) compliance.

## 7. Branding
- **Name**: DEEKOBBY AI Research Assistant
- **Tagline**: *"Smart research support for Ghana's nurses and health scholars."*
- **Logo**: generated and saved at `branding/deekobby_logo.png` — combines a heartbeat pulse/chat-bubble
  (healthcare + conversational AI) with a neural-network motif, in a teal/navy/gold palette conveying
  trust, healthcare, and technology.

## 8. What's included in this build (today)
- Working Streamlit web chat prototype (`app/`) with 4 modes, mode-specific system prompts, safety disclaimers, and pluggable LLM backend.
- Working **WhatsApp bot prototype** (`whatsapp_bot/`) built with Flask + Twilio, reusing the same modes/prompts/LLM logic — tested end-to-end (welcome flow, mode switching via number/keyword, mode-aware AI replies all confirmed working via simulated webhook calls).
- Both interfaces run in a **demo/offline mode** out of the box (no API key needed) so you can test the UI/UX immediately; add an API key to unlock full AI-generated responses on either interface — same `.env` pattern for both.
- **Brand logo** (`branding/deekobby_logo.png`) — a chat-bubble/heartbeat-pulse mark fused with a neural-network motif in teal/navy/gold, reflecting the healthcare + AI identity.
- `README.md` (root + `whatsapp_bot/`) with setup, testing, and deployment instructions for each interface.

## 9. Suggested Next Steps
1. Test both prototypes (web + WhatsApp) locally, decide on final feature priority for a real pilot.
2. Get an LLM API key (OpenAI, or any provider) to enable full responses on both interfaces.
3. Set up a free Twilio account + WhatsApp Sandbox (or apply for a WhatsApp Business number) to pilot the bot with real users — see `whatsapp_bot/README.md`.
4. Deploy the web app and/or WhatsApp bot to a persistent host (Streamlit Community Cloud / Render / Railway) so they're reachable outside your machine.
5. Identify a small pilot group (e.g., a nursing training college class) for feedback.
6. Start collecting a curated document set (Ghana MoH guidelines, WHO wound care protocols, open-access nursing journals) for future RAG grounding.
7. Before public launch: replace the WhatsApp bot's in-memory session store with Redis/DB, and add basic rate-limiting/cost controls on AI API usage.
