# TunnelAPI

![Overview](images/overview.png)

TunnelAPI is a powerful **OpenAI-compatible API Gateway** that interfaces with **Google Gemini 3** (and other models) via browser automation (Playwright). It enables you to use standard OpenAI clients (like the Python SDK, LangChain, etc.) to interact with Gemini's advanced web capabilities while managing sessions securely.

---

## 🚀 Quick Start (Docker Compose)

The easiest way to run TunelAPI.

### Prerequisites
1.  **Docker** & **Docker Compose** installed.
2.  **Python 3.10+** installed locally (only for the initial login step).

### Step 1: Clone & Setup
```bash
git clone https://github.com/tranngocduvnvp/TunnelAPI.git
cd TunnelAPI
cp .env.example .env
```

### Step 2: Generate Authentication (`auth.json`)
The Docker container runs headlessly and cannot show a login popup. You must log in once on your host machine to generate the session file.

1.  **Install prerequisites** (just for the login script):
    ```bash
    pip install playwright
    playwright install chromium
    ```
2.  **Run the login script**:
    ```bash
    python scripts/inspect_gemini_dom.py
    ```
    *   A Chrome window will open.
    *   **Log in** to your Google account.
    *   Once you see the chat interface, close the browser.
    *   A file named `auth.json` will be created in the project root.

### Step 3: Run with Docker
Now that `auth.json` exists, start the services:

```bash
docker compose up -d
```

### Step 4: Access
- **Backend API**: `http://localhost:8000`
- **Dashboard**: `http://localhost:3000`
- **API Docs**: `http://localhost:8000/docs`

### Step 5: Configure API Key

![Get API Key](images/getAPIkey.png)

1.  Open the Dashboard at `http://localhost:3000`.
2.  Go to **API Keys** > **New key**.
3.  Create a new key and use it in your requests.

---

## 🛠️ Manual Installation (Development)

If you want to develop or run without Docker, follow these steps.

### Prerequisites
- Python 3.10+
- Node.js 18+
- Conda (optional but recommended)

### 1. Backend Setup

```bash
# Create environment
conda create -n tunnelapi python=3.10 -y
conda activate tunnelapi

# Install dependencies
cd backend
pip install -r requirements.txt
playwright install
cd ..

# Run Backend
python -m app.main
# Server starts at http://localhost:8000
```
*Note: The backend will automatically launch a browser window for login if `auth.json` is missing.*

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run Development Server
npm run dev
# Dashboard starts at http://localhost:3000
```

---

## 🌟 Features

- **Standard OpenAI API**: Drop-in compatible endpoints (`/v1/chat/completions`, `/v1/models`).
- **Browser Automation**: Uses Playwright to drive the real Gemini Web UI.
- **Persistent Session**: Login once, run forever (or until cookies expire).
- **Dashboard**: View logs, track costs, and manage API keys.

## 🧪 Testing

![Demo](images/demo.png)

**Curl:**
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-3-pro",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

**Python:**
```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8000/v1", api_key="YOUR_KEY")
print(client.chat.completions.create(
    model="gemini-3-pro",
    messages=[{"role": "user", "content": "Hello"}]
).choices[0].message.content)
```
