# Sanad — AI Customer Support & Service Desk Intelligence

<p align="center">
  <strong>An AI-powered customer support platform that combines secure ticket management, multilingual RAG, hybrid retrieval, and human-supervised AI workflows.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit" alt="Streamlit" />
  <img src="https://img.shields.io/badge/LangGraph-Agent-1C3C3C" alt="LangGraph" />
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Qdrant-Vector%20Database-DC244C" alt="Qdrant" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker" alt="Docker" />
</p>

---

## Overview

**Sanad** is an AI-powered customer support and service desk intelligence platform designed to help support teams manage customer inquiries efficiently while maintaining security, privacy, and response accuracy.

The platform combines traditional ticket management capabilities with Generative AI to automate important parts of the customer support workflow.

Instead of generating responses from an LLM alone, Sanad uses a knowledge-grounded approach: customer inquiries are classified, relevant knowledge is retrieved, and responses are generated using the retrieved information with source citations.

An AI agent workflow orchestrated with **LangGraph** allows support agents to review, edit, approve, or cancel AI-generated responses before they are sent to customers.

The project uses a synthetic **Kemet Market** support environment and knowledge base for development and testing.

## Key Features

### 1. Ticket Management

- Create, retrieve, update, and manage customer support tickets.
- Support ticket ingestion through backend API endpoints and the Streamlit dashboard.
- Track ticket status, priority, department, category, channel, and language.
- Maintain ticket conversations and internal support notes.
- Store ticket and conversation data in PostgreSQL.

### 2. Authentication & Access Control

- User authentication and secure login/logout.
- JWT-based authentication.
- Role-Based Access Control (RBAC).
- Admin and Support Agent roles.
- Protected operations based on user permissions.
- User and team management.
- Audit logging for relevant system activities.

### 3. Privacy & PII Protection

- Detect Personally Identifiable Information (PII) in incoming customer messages.
- Use Microsoft Presidio for PII detection and anonymization.
- Redact sensitive information before processing it through AI components.
- Reduce unnecessary exposure of customer information.

### 4. AI-Powered Ticket Classification

Automatically analyze incoming tickets and identify relevant attributes, including:

- Department.
- Category.
- Priority.
- Language.
- Confidence score.

Classification helps route customer requests to the appropriate support team.

### 5. Knowledge Base Processing

- Process knowledge documents for retrieval.
- Extract and prepare document content.
- Split documents into manageable text chunks.
- Generate semantic embeddings using BGE-M3.
- Maintain source metadata for document references and page-level citations.
- Support Arabic and English knowledge content.

### 6. Hybrid Retrieval-Augmented Generation (RAG)

Sanad combines semantic and keyword-based retrieval to improve the relevance of retrieved knowledge.

**Dense Retrieval**
- Uses BGE-M3 embeddings.
- Stores and searches vectors through Qdrant.
- Retrieves semantically relevant knowledge passages.

**Sparse Retrieval**
- Uses BM25 for keyword-based retrieval.
- Helps identify relevant passages containing specific terms and expressions.

**Hybrid Retrieval**
- Combines dense and sparse retrieval results.
- Uses Reciprocal Rank Fusion (RRF) to merge ranked results.
- Provides a combined retrieval approach rather than relying on semantic similarity alone.

### 7. Grounded AI Response Generation

- Generate customer support responses using retrieved Knowledge Base context.
- Use a cloud-hosted LLM through Groq.
- Ground factual statements in retrieved knowledge.
- Include source citations referencing the original documents and pages.
- Validate citation coverage before presenting generated responses.
- Avoid unsupported policies, invented procedures, and unverified promises.

### 8. LangGraph Agent Workflow

Sanad uses LangGraph to orchestrate the AI-assisted support process.

The workflow connects the relevant processing stages, including knowledge retrieval, response generation, validation, and human review.

Key capabilities include:

- Structured agent workflow orchestration.
- Retrieval-grounded response generation.
- Citation validation.
- Human-in-the-Loop review.
- Workflow state management.

### 9. Human-in-the-Loop (HITL)

AI-generated responses are not automatically sent to customers.

A human support agent reviews the generated response and chooses one of three actions:

| Action | Description |
|---|---|
| Approve | Accept the generated response. |
| Edit | Modify the response before approval. |
| Cancel | Reject the response without sending it. |

Approved and edited responses are persisted as customer-facing messages, while cancelled responses are not sent.

This approach keeps support agents in control of customer-facing communication.

### 10. Streamlit Support Dashboard

The Streamlit frontend provides a workspace for support agents and administrators.

Current dashboard capabilities include:

- Sign in and sign out.
- Mandatory first-login password change.
- Overview and ticket queue.
- Ticket status, channel, and search filters.
- Ticket creation and details.
- Ticket classification information.
- Ticket status and text updates.
- Internal notes and conversation timeline.
- AI response generation and source citations.
- Approve, Edit, and Cancel workflow actions.
- Read-only browser for local Knowledge Base documents.
- Admin-only team management.
- Profile and password updates.
- Arabic and English interface support.

---

## System Architecture

The following diagram illustrates the main AI-assisted ticket processing flow.

```mermaid
flowchart TD
    A[Customer Ticket] --> B[FastAPI / Streamlit]
    B --> C[Authentication & Authorization]
    C --> D[PII Detection & Redaction]
    D --> E[AI Ticket Classification]
    E --> F[Knowledge Retrieval]

    F --> G[Dense Retrieval - BGE-M3]
    F --> H[Sparse Retrieval - BM25]

    G --> I[Hybrid Retrieval - RRF]
    H --> I

    I --> J[Retrieved Knowledge Context]
    J --> K[LLM Response Generation]
    K --> L[Citation Validation]

    L --> M[LangGraph Workflow]
    M --> N{Human Review}

    N -->|Approve| O[Save Customer-Facing Reply]
    N -->|Edit| P[Edit Response]
    P --> O
    N -->|Cancel| Q[Cancel Response]

    O --> R[PostgreSQL]
    Q --> R
```

### Main Infrastructure Components

| Component | Responsibility |
|---|---|
| FastAPI | Backend API and business logic |
| Streamlit | Support dashboard |
| PostgreSQL | Persistent application data |
| Qdrant | Vector storage and dense retrieval |
| BM25 | Sparse keyword retrieval |
| BGE-M3 | Semantic embeddings |
| Groq | Cloud LLM inference |
| LangGraph | AI workflow orchestration |
| Microsoft Presidio | PII detection and anonymization |
| Docker Compose | Local infrastructure services |

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Frontend Framework | Streamlit |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| Access Control | RBAC |
| LLM Integration | Groq |
| LLM Framework | LangChain |
| Agent Orchestration | LangGraph |
| Embedding Model | BGE-M3 |
| Vector Database | Qdrant |
| Sparse Retrieval | BM25 |
| Hybrid Retrieval | Reciprocal Rank Fusion (RRF) |
| Privacy | Microsoft Presidio |
| Testing | Pytest |
| Infrastructure | Docker Compose |
| Version Control | Git & GitHub |

---

## Project Structure

```text
Sanad/
│
├── app/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── database/
│   ├── knowledge_base/
│   ├── retrieval/
│   ├── schemas/
│   ├── security/
│   └── services/
│
├── frontend/
│   ├── services/
│   ├── README.md
│   ├── config.py
│   ├── i18n.py
│   ├── main.py
│   └── styles.py
│
├── data/
│   └── knowledge_base/
│       ├── markdown/
│       └── structured/
│
├── migrations/
│
├── scripts/
│
├── tests/
│
├── .env.example
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
├── run_sanad.py
└── README.md
```

---

## Getting Started

Follow these instructions to run Sanad locally on Windows.

### Prerequisites

Make sure the following tools are installed:

- Python 3.13 (the development environment version).
- Git.
- Docker Desktop with Docker Compose.
- A Groq API key.

### 1. Clone the Repository

```powershell
git clone https://github.com/MohamedArafa22/Sanad.git
```

Navigate to the project directory:

```powershell
cd Sanad
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run the following command for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### 3. Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the project dependencies:

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required values.

At minimum, configure your own JWT secret and Groq API credentials using the variable names expected by the application configuration.

Example:

```env
JWT_SECRET_KEY=replace-with-a-long-random-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

GROQ_API_KEY=your-groq-api-key
```

Check `app/core/config.py` for the complete set of application configuration variables before running the application.

**Important:** Never commit `.env`, API keys, database passwords, or production secrets to GitHub.

### 5. Start Infrastructure Services

Start PostgreSQL and Qdrant using Docker Compose:

```powershell
docker compose up -d
```

The provided Docker Compose configuration exposes:

| Service | Local Address |
|---|---|
| PostgreSQL | `localhost:5432` |
| Qdrant HTTP API | `http://localhost:6333` |
| Qdrant Dashboard | `http://localhost:6333/dashboard` |

The Compose file uses development credentials. Replace them with secure credentials before using the infrastructure outside a local development environment, and keep application database settings consistent with your configuration.

### 6. Apply Database Migrations

Run:

```powershell
alembic upgrade head
```

### 7. Run Sanad

Start the backend and frontend together:

```powershell
python run_sanad.py
```

The launcher starts both services.

Once running, access the application through:

| Service | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI Backend | http://127.0.0.1:8000 |
| Swagger API Documentation | http://127.0.0.1:8000/docs |
| ReDoc API Documentation | http://127.0.0.1:8000/redoc |
| Backend Health Check | http://127.0.0.1:8000/health |

To stop the application, press:

```text
CTRL + C
```

### Running Services Separately

If you prefer to start each service independently, use two terminal windows.

**Terminal 1 — Backend**

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend**

```powershell
python -m streamlit run frontend/main.py
```

If the backend runs on a different address, configure `SANAD_API_URL` for the frontend.

---

## Testing

Sanad includes automated tests and supporting manual test scripts.

Run the automated test suite from the repository root:

```powershell
pytest
```

Run the response generation service tests:

```powershell
pytest tests/test_response_generation_service.py -v
```

Run the agent node test script:

```powershell
python scripts/test_agent_nodes.py
```

The project has also been exercised through manual workflow scenarios covering:

- Ticket classification and routing.
- Knowledge retrieval and grounded response generation.
- Source citation coverage.
- Arabic and English ticket handling.
- LangGraph workflow completion.
- Human approval.
- Response editing and approval.
- Response cancellation.
- Persistence of approved customer-facing messages.

These scenarios are development validation examples, not a claim that every possible production scenario has been tested.

---

## Security & Privacy

Security and privacy are important parts of Sanad's design.

The platform includes:

- JWT-based authentication.
- Role-based authorization.
- Protected backend operations.
- PII detection and redaction.
- Audit logging.
- Human review before customer-facing AI responses are approved.

For local development, use synthetic customer information and development credentials.

Before production deployment, additional security hardening, secret management, infrastructure configuration, monitoring, and operational controls are required.

---

## Current Development Status

Sanad has progressed beyond a basic ticket management application into an integrated AI-assisted customer support workflow.

### Implemented Components

- Ticket management API and PostgreSQL persistence.
- Authentication, authorization, and RBAC.
- Admin and Support Agent roles.
- Audit logging.
- Streamlit dashboard and backend integration.
- PII detection and redaction.
- AI-powered ticket classification.
- Knowledge Base processing.
- Dense and sparse retrieval components.
- Hybrid retrieval using RRF.
- Grounded RAG response generation.
- Source citation handling and validation.
- LangGraph workflow orchestration.
- Human-in-the-Loop response review.
- Approve, Edit, and Cancel actions.
- Arabic and English interface and ticket scenarios.

### Ongoing Improvement Areas

- Improving hybrid retrieval relevance and evaluation.
- Expanding multilingual response quality tests.
- Improving citation semantic support, not only citation presence.
- Expanding automated workflow and integration tests.
- Evaluating response quality and retrieval performance.
- Further frontend refinement and usability improvements.
- Production deployment and operational hardening.

---

## Future Improvements

Potential future enhancements include:

- Advanced RAG evaluation using RAGAS.
- LLM observability and tracing using Langfuse.
- More comprehensive retrieval benchmarking.
- Expanded analytics for support teams.
- Additional knowledge-base management capabilities.
- More robust production deployment and monitoring.

These are improvement opportunities and should not be interpreted as currently available application features unless implemented and documented.

---

## Project Goal

The goal of Sanad is to demonstrate how modern Generative AI and agentic workflows can be integrated into a practical customer support system.

By combining secure backend engineering, hybrid information retrieval, grounded LLM responses, and human supervision, Sanad aims to make AI-assisted customer support more reliable, transparent, and controllable.

---

## Author

**Mohamed Arafa**

GitHub: [@MohamedArafa22](https://github.com/MohamedArafa22)

Project Repository: [Sanad](https://github.com/MohamedArafa22/Sanad)

---

<p align="center">
  <strong>Sanad — Smarter Support. Grounded Answers. Human Control.</strong>
</p>