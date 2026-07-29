"""
DEEKOBBY AI Research Assistant
LLM client abstraction layer.

This module isolates all "talk to an AI model" logic so the rest of the app
doesn't care which provider is used. It supports:

1. OpenAI-compatible APIs (OpenAI, Azure OpenAI-compatible gateways, or any
   self-hosted server implementing the /chat/completions interface) via
   environment variables.
2. A built-in "Demo Mode" that works with NO API key, so the app is testable
   immediately. Demo mode gives structured, templated guidance instead of a
   real model response, and clearly labels itself as such.
"""

import os

DEMO_MODE_NOTICE = (
    "\n\n---\n*🧪 Demo Mode response (no AI API key configured yet). "
    "Add an API key in your `.env` file to get full AI-generated answers. "
    "See README.md for setup instructions.*"
)


def is_live_mode_configured() -> bool:
    """Return True if an API key is set, meaning we can call a real LLM."""
    return bool(os.getenv("OPENAI_API_KEY"))


def _demo_response(mode_name: str, user_message: str) -> str:
    """A lightweight, templated fallback so the UI is fully testable offline."""
    templates = {
        "Research Assistant": (
            f"Here's a starting structure for your query on **\"{user_message}\"**:\n\n"
            "1. **Clarify your research question** — consider a PICO/PEO framing (Population, "
            "Intervention/Exposure, Comparison, Outcome).\n"
            "2. **Search strategy** — identify 3-5 key terms/synonyms; search databases such as "
            "PubMed, CINAHL, or African Journals Online (AJOL).\n"
            "3. **Study design considerations** — think about whether a quantitative, qualitative, "
            "or mixed-methods design best answers your question.\n"
            "4. **Citation style** — health sciences commonly use APA 7th or Vancouver; confirm your "
            "institution's requirement.\n\n"
            "Connect a live AI model to get a fully tailored response to your specific question."
        ),
        "Clinical Education Q&A": (
            f"Here's a general study approach for **\"{user_message}\"**:\n\n"
            "1. Break the topic into: **definition → cause/mechanism → signs & symptoms → "
            "management principles → nursing considerations**.\n"
            "2. Try self-testing with a few short-answer questions on each part.\n"
            "3. Relate the concept to a care-plan format (assessment, diagnosis, planning, "
            "implementation, evaluation) if relevant.\n\n"
            "Connect a live AI model to get full explanations and custom quiz questions."
        ),
        "Wound Care Support": (
            f"⚠️ Educational general-info only — not a diagnosis, for **\"{user_message}\"**:\n\n"
            "- Consider general wound bed assessment (tissue type, exudate, size, edges, "
            "surrounding skin - the TIME framework: Tissue, Infection/Inflammation, Moisture, Edge).\n"
            "- Watch for red-flag signs (spreading redness, fever, foul odor, increasing pain) — "
            "these need urgent clinician review.\n"
            "- Always follow your facility's wound care protocol and consult a wound care specialist "
            "or supervising clinician for actual patient management.\n\n"
            "Connect a live AI model for more detailed educational content."
        ),
        "Health Promotion Content": (
            f"Draft outline for a health promotion message on **\"{user_message}\"**:\n\n"
            "- **Hook**: A relatable opening line for the audience.\n"
            "- **Key message**: One clear, simple takeaway.\n"
            "- **Why it matters**: Brief, relatable reason.\n"
            "- **Call to action**: One specific, doable action.\n\n"
            "Connect a live AI model to generate the full, ready-to-use copy."
        ),
    }
    return templates.get(
        mode_name,
        f"(Demo mode) You asked about: \"{user_message}\". Connect a live AI model for a full response."
    )


def get_ai_response(system_prompt: str, mode_name: str, chat_history: list, user_message: str) -> str:
    """
    Get a response from the configured LLM, or fall back to demo mode.

    chat_history: list of {"role": "user"|"assistant", "content": str} prior turns (already excludes
                  the latest user_message, which is passed separately).
    """
    if not is_live_mode_configured():
        return _demo_response(mode_name, user_message) + DEMO_MODE_NOTICE

    try:
        from openai import OpenAI

        base_url = os.getenv("OPENAI_BASE_URL")  # optional, for OpenAI-compatible providers
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=base_url) if base_url \
            else OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.4"))

        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(chat_history)
        messages.append({"role": "user", "content": user_message})

        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
        )
        return completion.choices[0].message.content

    except Exception as e:  # noqa: BLE001
        return (
            "⚠️ There was an error contacting the AI service, so here is a demo-mode response instead.\n\n"
            + _demo_response(mode_name, user_message)
            + f"\n\n*(Error detail: {e})*"
        )
