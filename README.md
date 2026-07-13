# AI-First CRM HCP Module (Enterprise Edition)

An enterprise-grade, AI-powered CRM (Customer Relationship Management) module built for Healthcare Professional (HCP) interaction logging.

This project enables life science field representatives to chat with an AI assistant that automatically extracts context, classifies interaction status, detects required follow-ups, structures data into a form, and stores a professional CRM summary. It features a complete dashboard, data grid, file import module, and robust conversational memory.

---

## 🏗 Architecture Diagram

```mermaid
graph TD
    UI[Frontend: React/Vite]
    API[Backend: FastAPI]
    DB[(PostgreSQL Database)]
    LLM[Groq LLM]
    
    UI -->|REST /api/chat| API
    UI -->|REST /api/dashboard| API
    UI -->|REST /api/import| API
    
    API -->|LangGraph State| Agent
    Agent -->|Structured Output| LLM
    Agent -->|Execute Tool| Tools
    
    Tools -->|Read/Write| DB
    API -->|Direct Queries| DB
```

---

## 🧠 LangGraph Workflow

The chat AI operates on a stateful graph powered by `langgraph` and `MemorySaver`.

```mermaid
graph TD
    User((User Input)) -->|Messages & Form State| Agent
    Agent -->|Tool Calls| Tools
    Tools -->|Log Interaction| DB
    Tools -->|Validate Info| Agent
    Tools -->|Classify Status| Agent
    Tools -->|Generate CRM Summary| Agent
    Tools -->|Submit Response| User
    
    Agent -.-> |Wait for missing info| User
```

1. **Agent Node**: Processes user input alongside the current conversational history (MemorySaver).
2. **Tool Node**: Evaluates which action to take:
   - **Classify Interaction**: Determines if the HCP visit resulted in Confirmed, Hold, or Rejected.
   - **Validate**: Checks if all necessary data points are gathered.
   - **Generate Summary**: Uses AI to condense the transcript into a professional CRM summary and recommends follow-ups.
   - **Log Interaction**: Safely persists the extracted information to PostgreSQL.
   - **Submit Response**: Outputs the JSON mapping of the agent's message and structured form data back to the UI.

---

## 🚀 Features & Upgrades

1. **Conversation Memory**: Full persistence using `langgraph.checkpoint.memory.MemorySaver`.
2. **Structured LLM Output**: Uses reliable Pydantic tool-calling schemas instead of raw markdown parsing.
3. **AI File Import**: Drag-and-drop parsing of `.csv`, `.xlsx`, and `.docx`. AI automatically parses unformatted text into structured interactions.
4. **CRM Dashboard**: Real-time KPIs, charts (using `Recharts`), and status breakdowns.
5. **Interaction Management**: A robust data table with filtering, search, pagination, and deletion features.
6. **Advanced AI Summaries**: Beyond just notes, the AI generates key discussion points and recommended follow-up actions.
7. **Premium Aesthetics**: Redesigned UI with glassmorphism, modern CSS typography (Inter), and dynamic responsive layouts.
8. **Docker Compose**: Containerized execution for the frontend, backend, and PostgreSQL database.

---

## 💻 Tech Stack

**Frontend**:
- React 19 / Vite
- React Router DOM
- Redux Toolkit
- Recharts (Analytics)
- Vanilla CSS (Premium Aesthetics)
- Lucide React (Icons)

**Backend**:
- FastAPI (Python)
- LangGraph & LangChain
- Groq (LLM Inference)
- SQLAlchemy (ORM)
- PostgreSQL / SQLite
- Pandas / openpyxl / python-docx (File Processing)

---

## 🛠 Installation & Setup

### Method 1: Docker Compose (Recommended)

1. Ensure Docker Desktop is installed and running.
2. Add your Groq API key to `api/.env`:
   ```env
   GROQ_API_KEY=your_api_key
   ```
3. Run the complete stack:
   ```bash
   docker-compose up --build
   ```
4. Access the applications:
   - **Frontend**: http://localhost:3000
   - **Backend API Docs**: http://localhost:8000/docs

### Method 2: Manual Local Setup

**1. Backend**
```bash
cd api
python -m venv venv
# Windows: venv\Scripts\activate | Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Set `.env` in `api/`:
```env
GROQ_API_KEY=your_api_key
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/crm_hcp_db
# Or use SQLite: sqlite:///./crm_hcp.db
```

Run Backend:
```bash
python -m uvicorn index:app --reload --port 8000
```

**2. Frontend**
```bash
cd frontend
npm install
npm run dev
```

---

## 🎨 Design Decisions

1. **Vanilla CSS over Tailwind**: To achieve a bespoke, premium aesthetic without utility-class clutter, maintaining flexibility over hover states and modern grid layouts.
2. **Tool-based Structured Output**: Rather than relying on `with_structured_output` (which sometimes conflicts with ReAct tool-calling in older LangChain versions), the AI strictly utilizes a `submit_response` tool to bridge conversational responses with React Form State.
3. **In-Memory Checkpointing**: Used for the demo context to persist conversation context reliably per `thread_id` without requiring Redis.

---

## 🔮 Future Enhancements

- **User Authentication**: Implement JWT/OAuth flows for specific field reps.
- **AI Duplicate Detection**: Add semantic similarity search (using vector DBs) to flag highly similar historical notes prior to logging.
- **Timeline View**: Build an interactive chronological timeline showing the lifecycle of a specific interaction.
- **Export Capabilities**: Allow exporting of the dashboard charts to PDF or Interactions List to CSV.
