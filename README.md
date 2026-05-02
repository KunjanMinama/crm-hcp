# CRM HCP Module – AI-First Log Interaction Screen

An AI-powered Customer Relationship Management (CRM) system focused on the Healthcare Professional (HCP) module. Built for pharmaceutical field representatives to log interactions via a structured form or a conversational AI chat interface.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Redux Toolkit |
| Backend | Python, FastAPI |
| AI Agent | LangGraph, LangChain |
| LLM | Groq (gemma2-9b-it) |
| Database | PostgreSQL |
| Font | Google Inter |

---

## Project Structure

crm-hcp-module/
├── database/
│   └── schema.sql
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── requirements.txt
│   ├── .env
│   ├── routers/
│   │   ├── interactions.py
│   │   ├── hcps.py
│   │   └── chat.py
│   └── agent/
│       ├── tools.py
│       └── graph.py
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── app/store.js
│   │   ├── features/
│   │   │   ├── interactions/interactionSlice.js
│   │   │   └── chat/chatSlice.js
│   │   ├── components/
│   │   │   ├── LogInteractionForm.jsx
│   │   │   └── AIChatPanel.jsx
│   │   ├── pages/LogInteractionPage.jsx
│   │   ├── api/axiosConfig.js
│   │   ├── App.jsx
│   │   └── index.js
│   ├── package.json
│   └── .env
└── README.md
---

## LangGraph Agent & Tools

The LangGraph agent acts as an intelligent middleware between the field rep and the CRM database. It processes natural language input, decides which tool to call, executes it, and returns a response.

### 5 LangGraph Tools

| # | Tool | Description |
|---|------|-------------|
| 1 | log_interaction | Logs a new HCP interaction. Uses Groq LLM to generate AI summary, detect sentiment, and flag follow-ups |
| 2 | edit_interaction | Edits an existing interaction. Re-generates AI summary if topics are updated |
| 3 | get_hcp_interaction_history | Retrieves full interaction history for a given HCP |
| 4 | summarize_interaction | Extracts structured data from raw text or voice note transcripts using LLM |
| 5 | schedule_follow_up | Marks an interaction as requiring follow-up and saves notes |

---

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL
- Groq API Key (https://console.groq.com)

---

### 1. Database Setup

psql -U postgres
CREATE DATABASE crm_hcp;
\c crm_hcp
\i database/schema.sql
---

### 2. Backend Setup

cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your credentials:
# DATABASE_URL=postgresql://postgres:password@localhost:5432/crm_hcp
# GROQ_API_KEY=your_groq_api_key_here

# Run the server
uvicorn main:app --reload --port 8000
Backend will be live at: http://localhost:8000
API Docs at: http://localhost:8000/docs

---

### 3. Frontend Setup

cd frontend

# Install dependencies
npm install

# Create .env file
echo "REACT_APP_API_URL=http://localhost:8000/api" > .env

# Start the app
npm start
Frontend will be live at: http://localhost:3000

---

## Features

### Log Interaction Screen
- Left Panel – Structured form with HCP name, interaction type, date, time, attendees, topics discussed, materials shared and follow-up fields
- Right Panel – AI Assistant chat interface powered by LangGraph + Groq

### AI Chat Interface
- Field reps can describe interactions in natural language
- LLM extracts structured data automatically
- Generates professional summaries and detects sentiment
- Full conversation history stored per session

### Form Interface
- Dropdown HCP search
- Interaction type selection
- Attendee tagging
- Materials search and add
- Follow-up checkbox with notes

---

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/hcps/ | List all HCPs |
| POST | /api/hcps/ | Create HCP |
| GET | /api/interactions/ | List all interactions |
| POST | /api/interactions/ | Create interaction |
| PUT | /api/interactions/{id} | Update interaction |
| DELETE | /api/interactions/{id} | Delete interaction |
| POST | /api/chat/ | Send message to AI agent |
| GET | /api/chat/history/{user_id} | Get chat history |
| DELETE | /api/chat/history/{user_id} | Clear chat history |

---

## Environment Variables

### Backend .env
DATABASE_URL=postgresql://postgres:password@localhost:5432/crm_hcp
GROQ_API_KEY=your_groq_api_key_here
### Frontend .env
REACT_APP_API_URL=http://localhost:8000/api
---

## Notes
- Default user_id is 1 — seed a user in the database before testing
- Groq model used: gemma2-9b-it
- All code is AI-generated as per task requirements