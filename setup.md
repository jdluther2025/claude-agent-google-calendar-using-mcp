# Setup Guide — Claude + Google Calendar via MCP

## Step 1 — Install the Google Workspace CLI

The Google Workspace CLI (`gws`) is the official Google tool that exposes Workspace APIs
as MCP tools. It dynamically builds its command surface from Google's Discovery Service —
no manual schema writing required.

```bash
npm install -g @googleworkspace/cli
```

Verify the install:

```bash
gws --version
```

---

## Step 2 — Create a Google Cloud Project and Enable APIs

Run the interactive setup:

```bash
gws auth setup
```

This will:
- Walk you through creating a GCP project
- Enable the Calendar API
- Configure OAuth credentials

If you prefer manual setup:
1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project
3. Enable the **Google Calendar API**
4. Go to **APIs & Services → Credentials → Create OAuth 2.0 Client ID**
5. Set application type to **Desktop**
6. Download the JSON and save to `~/.config/gws/client_secret.json`

> 💡 If using an external OAuth app, add your Google account as a test user under
> **OAuth consent screen → Test users**.

---

## Step 3 — Authenticate

**On a local machine (Mac/Linux with a browser):**

```bash
gws auth login
```

Follow the browser prompt to grant Calendar access. Credentials are stored locally —
you only need to do this once.

**On a headless server (EC2, no browser):**

Option A — authenticate on your local machine first, then copy credentials to the server:

```bash
# On your local machine
gws auth login
gws auth export --unmasked > gws-credentials.json

# Copy to your server
scp gws-credentials.json user@your-ec2-host:~/.config/gws/credentials.json
```

Option B — use the `--no-browser` flag on the server and paste the URL manually:

```bash
gws auth login --no-browser
# Copy the URL printed to the terminal, open it in a local browser,
# complete the OAuth flow, and paste the authorization code back.
```

> 💡 Running on a cloud server is the recommended approach for production and for teams
> — your Google credentials never touch local developer machines.

---

## Step 4 — Verify the MCP Server

Start the MCP server and confirm it exposes Calendar tools:

```bash
gws mcp -s calendar
```

You should see the server start on stdio. Press `Ctrl+C` to stop.

---

## Step 5 — Set Up Python Environment

```bash
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install the Anthropic SDK with MCP support
pip install "anthropic[mcp]"

# Set your API key
export ANTHROPIC_API_KEY=sk-ant-...

# Set the model (defaults to claude-opus-4-6)
export MODEL="claude-opus-4-6"
```

---

## You're Ready

Run the agent:

```bash
python3 calendar_agent.py
```
