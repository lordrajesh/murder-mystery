# AI Murder Mystery 🔍

A production-inspired AI game that generates a fresh crime scene and suspects every game. Interrogate AI-powered suspects with isolated memory and find the killer.

## How It Works

    New Game
    → LLM generates crime scene + 4 suspects + killer
    → Player interrogates suspects
    → Each suspect remembers entire conversation
    → Player makes final accusation
    → Reveal!

## Key Concepts

**Multi-agent isolated memory** — each suspect is a separate LLM instance with its own SQLite memory store. Conversations never bleed between suspects.

**Per-suspect consistency** — the killer always lies and sticks to their alibi. Innocent suspects answer honestly but may be evasive. Each remembers everything you asked before.

**Dynamic game generation** — fresh crime scene, suspects, and killer every game via structured LLM output.

## Tech Stack

| Component | Free (This Project) | Production Equivalent |
|---|---|---|
| LLM | Groq llama-3.3-70b-versatile | Azure OpenAI GPT-4 / AWS Bedrock |
| Memory | SQLite per suspect | Azure Cosmos DB / DynamoDB |
| UI | Streamlit | React enterprise portal |
| Backend | FastAPI | AWS Lambda / Azure Functions |

## Project Structure

    murder-mystery/
    ├── backend/
    │   ├── main.py          # FastAPI app + endpoints
    │   ├── generator.py     # LLM game + suspect generation
    │   ├── interrogator.py  # Questioning with isolated memory
    │   ├── database.py      # SQLite operations
    │   └── config.py        # Settings
    ├── frontend/
    │   └── app.py           # Streamlit UI
    └── requirements.txt

## Run Locally

### Prerequisites
- Python 3.10+
- Groq API key (free at [console.groq.com](https://console.groq.com))

### Setup
```bash
git clone https://github.com/lordrajesh/murder-mystery.git
cd murder-mystery
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
```

### Configure

GROQ_API_KEY=your_groq_api_key_here

### Start
```bash
# Terminal 1
cd backend && uvicorn main:app --reload

# Terminal 2
cd frontend && streamlit run app.py
```

## Key Concepts Demonstrated
- **Multi-agent architecture** — each suspect is an independent LLM agent
- **Isolated memory** — per-suspect SQLite memory, never shared
- **Structured LLM output** — JSON game generation with retry logic
- **Production mapping** — every component maps to enterprise equivalent