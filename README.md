# 🏥 AI-First CRM HCP Module

An AI-powered CRM application for Healthcare Professional (HCP) interaction management.

This project allows medical representatives to log doctor interactions using either a structured form or a conversational AI assistant. The AI automatically extracts important details, assists in filling the form, classifies interactions, and stores them in the CRM.

---

# 🚀 Features

- 🤖 AI-powered interaction logging
- 💬 Conversational chat interface
- 📝 Structured CRM form
- 🔍 Automatic HCP information extraction
- ✏️ Edit existing interactions
- 📊 Dashboard with interaction statistics
- 📁 Bulk data import (CSV/Excel)
- 🗄️ PostgreSQL database integration
- ⚡ FastAPI backend
- ⚛️ React frontend
- 🧠 LangGraph workflow with Groq LLM

---

# 🛠️ Tech Stack

## Frontend

- React
- React Router
- Axios
- CSS

## Backend

- Python
- FastAPI
- SQLAlchemy
- LangChain
- LangGraph
- Groq API

## Database

- PostgreSQL

---

# 🧠 LangGraph Workflows

This project uses LangGraph to orchestrate AI workflows.

Implemented workflows:

1. Log Interaction
2. Edit Interaction
3. Extract HCP Information
4. Interaction Status Classification
5. Follow-up Recommendation

These workflows allow the application to process natural language input and convert it into structured CRM data.

---

# 📂 Project Structure

```
crm-hcp-module/

│
├── frontend/
│   ├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   └── App.jsx
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── routers/
│   ├── agent.py
│   ├── tools.py
│   └── requirements.txt
│
└── README.md
```

---

# ⚙️ Installation

## 1. Clone Repository

```bash
git clone <your-repository-url>

cd crm-hcp-module
```

---

# Backend Setup

## Create Virtual Environment

Windows

```bash
python -m venv venv
```

Activate

```bash
venv\Scripts\activate
```

Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create a `.env` file inside the backend folder.

Example:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/crm_db

GROQ_API_KEY=your_groq_api_key
```

---

## Run Backend

```bash
python -m uvicorn main:app --reload --port 8000
```

Backend will start at

```
http://localhost:8000
```

---

# Frontend Setup

Navigate to frontend

```bash
cd frontend
```

Install packages

```bash
npm install
```

Run React application

```bash
npm run dev
```

Frontend will start at

```
http://localhost:5173
```

---

# Database

Create a PostgreSQL database.

Example

```
crm_db
```

Update your connection string in the `.env` file.

The application will automatically create required tables on startup.

---

# API Endpoints

| Method | Endpoint | Description |
|----------|----------------|------------------------------|
| POST | /api/chat | AI chat interaction |
| GET | /api/interactions | Get all interactions |
| POST | /api/interactions | Create interaction |
| PUT | /api/interactions/{id} | Edit interaction |
| GET | /api/dashboard | Dashboard statistics |
| POST | /api/import | Import CSV/Excel |

---

# Application Workflow

```
User

↓

React Frontend

↓

FastAPI Backend

↓

LangGraph

↓

Groq LLM

↓

Extract Information

↓

Classify Interaction

↓

Generate Follow-up

↓

Save to PostgreSQL

↓

Return Response
```

---

# Future Improvements

- Voice-based interaction logging
- OCR support for doctor's visiting cards
- Calendar integration for follow-up reminders
- Email notifications
- Analytics dashboard
- Multi-user authentication
- Role-based access control

---

# Screenshots

You can add screenshots here.

Example:

```
screenshots/

dashboard.png

chat-interface.png

interaction-form.png
```

---

# Author

**Dharaneesh S**

MERN Stack & Full Stack Developer

GitHub: https://github.com/your-username

LinkedIn: https://linkedin.com/in/your-profile

---

# License

This project was developed as part of a technical assignment and is intended for learning and demonstration purposes.
