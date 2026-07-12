# AI-First CRM HCP Module

This project is an AI-powered CRM (Customer Relationship Management) module built for Healthcare Professional (HCP) interaction logging.

Users can either fill in a structured form manually or simply chat with the AI assistant. The AI understands the conversation, extracts important information, automatically fills the form, validates the data, generates a CRM summary, and stores the interaction in the database.

---

## Tech Stack

### Frontend
- React
- Redux Toolkit
- Axios
- Vite
- CSS

### Backend
- FastAPI
- Python
- LangGraph
- LangChain
- Groq LLM
- SQLAlchemy
- MySQL / PostgreSQL

---

## Features

- AI Chat Assistant
- Structured Interaction Form
- Automatic Form Filling
- Edit Interaction
- Interaction Status Classification
- Interaction Validation
- CRM Summary Generation
- Database Storage
- Responsive UI

---

## LangGraph Tools

The application uses five LangGraph tools:

1. **Log Interaction**
   - Extracts details from the conversation.
   - Automatically fills the interaction form.
   - Saves new interactions.

2. **Edit Interaction**
   - Updates an existing interaction.

3. **Classify Interaction Status**
   - Determines whether the interaction is:
     - Confirmed
     - Hold
     - Rejected
   - Extracts the reason when required.

4. **Interaction Validation**
   - Checks whether all required information is available.
   - If something is missing, the AI asks only for the missing details.

5. **Generate CRM Summary**
   - Creates a short professional summary of the interaction.
   - Stores the summary with the interaction.

---

## Project Structure

```
crm-hcp-module
│
├── frontend
│   ├── src
│   ├── public
│   └── package.json
│
├── backend
│   ├── main.py
│   ├── agent.py
│   ├── tools.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── config.py
│   └── requirements.txt
│
└── README.md
```

---

## Backend Setup

### 1. Go to the backend folder

```bash
cd backend
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows

```bash
venv\Scripts\activate
```

Mac/Linux

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Create a `.env` file

Example:

```env
GROQ_API_KEY=your_api_key

DATABASE_URL=mysql+pymysql://username:password@localhost/crm_hcp

MODEL_NAME=your_supported_groq_model
```

### 6. Run the backend

```bash
python -m uvicorn main:app --reload --port 8000
```

Backend runs at:

```
http://127.0.0.1:8000
```

API Documentation:

```
http://127.0.0.1:8000/docs
```

---

## Frontend Setup

Go to the frontend folder

```bash
cd frontend
```

Install packages

```bash
npm install
```

Run the frontend

```bash
npm run dev
```

Frontend runs at

```
http://localhost:5173
```

---

## Running the Project

### Terminal 1

```bash
cd backend

venv\Scripts\activate

python -m uvicorn main:app --reload --port 8000
```

### Terminal 2

```bash
cd frontend

npm install

npm run dev
```

Open the application:

```
Frontend:
http://localhost:5173

Backend:
http://127.0.0.1:8000

Swagger:
http://127.0.0.1:8000/docs
```

---

## Application Flow

```
User chats with AI
        │
        ▼
LangGraph Agent
        │
        ▼
Extract Information
        │
        ▼
Auto-fill Form
        │
        ▼
Validate Data
        │
        ▼
Generate CRM Summary
        │
        ▼
Save to Database
```

---

## Folder Overview

| File | Purpose |
|------|---------|
| `frontend/src/components` | UI components |
| `frontend/src/store` | Redux state management |
| `main.py` | FastAPI server and API routes |
| `agent.py` | LangGraph workflow |
| `tools.py` | LangGraph tools |
| `models.py` | Database models |
| `schemas.py` | API request/response models |
| `database.py` | Database connection |
| `config.py` | Application configuration |

---

## Notes

- Make sure the backend is running before starting the frontend.
- Add your Groq API key in the `.env` file.
- Configure the correct database connection before running the project.
- If the Groq model specified in the assignment is no longer available, configure a currently supported Groq model while keeping the required Groq and LangGraph architecture.

---

## Author

Developed as part of an AI-First CRM HCP Module technical assignment using React, FastAPI, LangGraph, Groq, and SQL.
