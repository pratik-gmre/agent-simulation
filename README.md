# 🤖 OpenAI Agent — FastAPI + Tool Use

A simple AI agent built with **OpenAI**, **FastAPI**, and managed with **uv**.

---

## 📁 Project Structure

```
openai_agent/
├── main.py               # FastAPI app + routes
├── src/
│   ├── config.py         # Settings loaded from .env
│   ├── agent/
│   │   └── agent.py      # Agentic loop (OpenAI tool-use)
│   └── tools/
│       └── tools.py      # Tool functions + OpenAI schemas
├── static/
│   └── index.html        # Chat UI
├── .env                  # Your API keys (never commit this)
├── .env.example          # Template to share with team
├── pyproject.toml        # Project deps (uv)
└── README.md
```

---

## ⚡ Setup with uv

### 1. Install uv (if not already installed)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Initialize and install dependencies
```bash
cd openai_agent
uv sync
```

### 3. Add your API key to `.env`
```bash
# Edit .env and replace the placeholder:
OPENAI_API_KEY=sk-...your-key-here...
```

### 4. Run the server
```bash
uv run uvicorn main:app --reload --port 8000
```

### 5. Open in browser
```
http://localhost:8000
```

---

## 🛠 Available Tools

| Tool | Description |
|------|-------------|
| `calculator` | Evaluate math expressions (`sqrt`, `sin`, `log`, `**`, etc.) |
| `get_current_datetime` | Get current UTC date, time, and weekday |
| `word_counter` | Count words, characters, and sentences |
| `unit_converter` | Convert km↔miles, kg↔lbs, °C↔°F, m↔ft, L↔gal |

---

## 📡 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Chat UI |
| `POST` | `/chat` | Send a message to the agent |
| `GET` | `/tools` | List all available tools |
| `GET` | `/health` | Health check + model info |

### Example API call
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Convert 100km to miles", "history": []}'
```

---

## 🧠 How the Agent Works (OpenAI Tool-Use Loop)

```
User message
     ↓
Send to OpenAI (with tool schemas)
     ↓
Model decides to call a tool?
  YES → Execute tool → Append result → Loop back
  NO  → Return final answer to user
```

This is the standard **ReAct-style** agentic loop. The model keeps
calling tools until it has enough information to answer.

---

## ➕ Adding a New Tool

1. Write a Python function in `src/tools/tools.py`
2. Add its JSON schema to the `TOOLS` list
3. Register it in `TOOL_MAP`

Done — the agent picks it up automatically!
