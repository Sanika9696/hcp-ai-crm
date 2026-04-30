# HCP AI-First CRM - Interaction Module

A full-stack AI-First CRM system focused on the Healthcare Professional (HCP) interaction logging.

## Tech Stack
- **Frontend**: React 18, Redux Toolkit, Vanilla CSS, Inter Font.
- **Backend**: FastAPI, LangGraph, Groq (Llama 3.3 & Gemma 2), SQLAlchemy.
- **Database**: PostgreSQL 18 (via Homebrew on Mac).

## Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 18
- Groq API Key (from [console.groq.com](https://console.groq.com))

## Setup Instructions

### Backend
1. Navigate to `backend/`
2. Create and activate a virtual environment: `python -m venv venv && source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Create a `.env` file:
   ```env
   GROQ_API_KEY=your_key_here
   DATABASE_URL=postgresql+psycopg2://your_username@localhost:5432/hcp_crm
   ```
5. Run the server: `uvicorn main:app --reload --port 8000`

### Frontend
1. Navigate to `frontend/`
2. Install dependencies: `npm install`
3. Create a `.env` file:
   ```env
   VITE_API_URL=http://localhost:8000/api
   ```
4. Run the app: `npm run dev`

## AI Tools
The system uses a LangGraph agent with 5 specialized tools:
1. `log_interaction`: Parse natural language to fill the form.
2. `edit_interaction`: Update specific fields based on instructions.
3. `summarize_interaction`: Regenerate professional notes.
4. `get_hcp_history`: Summarize past interactions with a doctor.
5. `suggest_next_action`: Recommend prioritized next steps.

## Example Prompts
- "Today I met Dr. Sarah Smith and discussed CardioMax efficiency. Sentiment was positive, it was an in-person visit and I shared brochures and clinical data."
- "Actually the doctor's name was Dr. John Patel and the sentiment was neutral."
- "What should I do next after this interaction?"
