# DEEKOBBY AI — Deployment Guide (Step by Step)

This walks you through everything needed to get **both** the web chat app and the WhatsApp bot live on
the internet, with **Render** as the hosting platform (free tier, works well for both a Streamlit app and
a Flask app from one repo).

You'll do 4 things in order:
1. Get an OpenAI API key (so the deployed apps run in full Live AI mode)
2. Create a GitHub account + push this code to a repo
3. Deploy both services on Render
4. Connect the deployed WhatsApp bot URL to Twilio

Everything below assumes no prior accounts — follow in order.

---

## Part 1 — Get an OpenAI API Key

1. Go to https://platform.openai.com/signup and create an account (or sign in).
2. Add billing details: https://platform.openai.com/account/billing/overview — OpenAI requires a card on
   file even for small usage; you can set a low monthly spend limit here to control costs.
3. Create a key: https://platform.openai.com/api-keys → **"Create new secret key"**.
4. **Copy it immediately** (starts with `sk-...`) — OpenAI only shows it once. Save it somewhere safe
   temporarily (e.g., a password manager); you'll paste it into Render in Part 3.

> 💡 Cost note: `gpt-4o-mini` (the default model this project uses) is inexpensive — typically fractions of
> a cent per chat message — good for a pilot. You can monitor usage/spend at
> https://platform.openai.com/usage.

---

## Part 2 — Create a GitHub Account & Push the Code

### 2.1 Create a GitHub account
1. Go to https://github.com/signup and create a free account.

### 2.2 Create a new repository
1. Once logged in, click the **"+"** icon (top right) → **"New repository"**.
2. Name it, e.g., `deekobby-ai`.
3. Keep it **Public** or **Private** (either works with Render's free tier).
4. **Do NOT** check "Add a README" (we already have one) — leave it empty.
5. Click **"Create repository"**. GitHub will show you a page with commands — keep that tab open.

### 2.3 Push this project to your new repo
This project is already prepared as a git repository in your workspace at `deekobby-ai/`. From a terminal
with access to this workspace, run (replace `YOUR-USERNAME` and `YOUR-REPO` with your actual GitHub
username and repo name):

```bash
cd deekobby-ai
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git
git branch -M main
git push -u origin main
```

If prompted for credentials, GitHub no longer accepts your account password for this — you'll need a
**Personal Access Token**:
1. Go to https://github.com/settings/tokens → **"Generate new token (classic)"**.
2. Give it `repo` scope, generate it, and copy the token.
3. When `git push` asks for a password, paste the token instead.

> Alternative: if you'd rather not run git commands, you can also use GitHub's web uploader
> ("Add file" → "Upload files" on your new repo page) and drag in the `deekobby-ai` folder contents —
> slightly more manual but works fine for a one-time push.

Once pushed, refresh your GitHub repo page — you should see all the project files
(`app/`, `whatsapp_bot/`, `docs/`, `branding/`, `render.yaml`, etc.).

---

## Part 3 — Deploy Both Services on Render

1. Go to https://render.com and sign up (you can sign up directly with your GitHub account — this also
   makes connecting the repo automatic).
2. On the Render dashboard, click **"New +"** → **"Blueprint"**.
3. Connect your GitHub account if prompted, then select the `deekobby-ai` repo you just pushed.
4. Render will detect the `render.yaml` file in the repo root and show you **two services** it's about to
   create:
   - `deekobby-ai-webapp` (the Streamlit web chat app)
   - `deekobby-ai-whatsapp-bot` (the Flask/Twilio WhatsApp bot)
5. Click **"Apply"** to create both services. Render will start building/deploying them — this takes a
   few minutes the first time.
6. **Add your OpenAI API key to both services** (required for Live AI mode):
   - Go to each service individually (`deekobby-ai-webapp`, then `deekobby-ai-whatsapp-bot`) →
     **"Environment"** tab → find `OPENAI_API_KEY` → click to edit → paste your key from Part 1 → **Save**.
   - Render will automatically redeploy the service after you save the env var.
7. Once both show a green **"Live"** status, click each service's URL at the top of its page:
   - The web app URL (e.g., `https://deekobby-ai-webapp.onrender.com`) — open it, you should see the
     DEEKOBBY AI chat interface, with "✅ Live AI mode active" in the sidebar.
   - The WhatsApp bot URL (e.g., `https://deekobby-ai-whatsapp-bot.onrender.com`) — opening it directly in
     a browser just shows a small status page; the real usage happens via the `/whatsapp` endpoint, which
     Twilio will call (next part).

> ⚠️ **Free tier note**: Render's free web services "spin down" after ~15 minutes of no traffic, and take
> ~30-60 seconds to "wake up" on the next request. This is fine for a pilot/demo, but for real production
> use with nurses/students expecting instant replies, consider Render's low-cost "Starter" paid plan
> (~$7/month per service) to keep them always-on.

---

## Part 4 — Connect the Deployed WhatsApp Bot to Twilio

1. Go to https://www.twilio.com/try-twilio and create a free account (if you haven't already).
2. In the Twilio Console, go to **Messaging → Try it out → Send a WhatsApp message** to open the
   **WhatsApp Sandbox**.
3. From your own phone's WhatsApp, send the shown join code (e.g., `join xxxx-xxxx`) to the Twilio sandbox
   number — this activates the sandbox for your number.
4. Still on that Sandbox settings page, find **"When a message comes in"** and set it to your deployed
   Render WhatsApp bot URL + `/whatsapp`, e.g.:
   ```
   https://deekobby-ai-whatsapp-bot.onrender.com/whatsapp
   ```
   Method: `POST`. Click **Save**.
5. From your phone, message the Twilio sandbox number, e.g. send `hi` — you should get the DEEKOBBY AI
   welcome message and menu back on WhatsApp. 🎉

### Going beyond the sandbox (for real public use)
The Sandbox requires every user to send a join code first, and is meant for testing. For real deployment
to nurses/students broadly, you'll eventually want a **Twilio WhatsApp Business Profile** (or Meta's
WhatsApp Cloud API directly), which gives you a dedicated number anyone can message without a join code.
This requires business verification and takes a bit longer to set up — happy to walk through it whenever
you're ready to move from pilot to public launch.

---

## Quick Reference — What Goes Where

| Thing | Where to get/set it |
|---|---|
| OpenAI API key | https://platform.openai.com/api-keys → paste into Render env vars for **both** services |
| GitHub repo | https://github.com/new → push code from `deekobby-ai/` folder |
| Render services | https://render.com → New+ → Blueprint → select your repo (uses `render.yaml`) |
| Twilio WhatsApp webhook | Twilio Console → Sandbox settings → point to `<your-render-bot-url>/whatsapp` |

## Troubleshooting

- **Web app shows "Demo mode" instead of "Live AI mode"** → check that `OPENAI_API_KEY` is set correctly
  in that service's Render Environment tab, with no extra spaces, and that the service redeployed after
  saving it.
- **WhatsApp bot doesn't reply** → check Render's "Logs" tab for that service for errors; also confirm the
  Twilio webhook URL exactly matches your Render URL + `/whatsapp` and method is `POST`.
- **Render build fails** → check the "Logs" tab during build; most common cause is a typo in
  `requirements.txt` or `rootDir` in `render.yaml` not matching the actual folder name.
- **First request is slow** → expected on Render's free tier after inactivity (see note in Part 3);
  upgrade to a paid plan to avoid this for real users.
