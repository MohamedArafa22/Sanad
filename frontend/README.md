# Sanad Frontend

A bilingual (Arabic/English) Streamlit workspace wired to the existing Sanad FastAPI routes.

## Run

From the repository root, with the project virtual environment activated:

```powershell
python run_sanad.py
```

Or run the services separately:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
python -m streamlit run frontend/main.py
```

Set `SANAD_API_URL` if the API is not at `http://127.0.0.1:8000`.

## Included screens

- Sign in / sign out and mandatory first-login password change
- Overview and ticket queue with status/channel/search filters
- Ticket creation, details, classification display, status/text updates
- Internal ticket notes and message timeline
- LangGraph agent workflow with source citations and Approve / Edit / Cancel decisions
- Read-only browser for the local Kemet Market Markdown knowledge files
- Admin-only team management (create, edit, activate/deactivate)
- Profile and password update

The current backend does not expose audit-log browsing, knowledge-base ingestion/management, standalone RAG search, or a global recommendation-history endpoint. The frontend intentionally does not invent these APIs. Knowledge documents are displayed from the repository's local `data/knowledge_base/markdown` folder.
