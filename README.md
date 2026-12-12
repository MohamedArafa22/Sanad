# Sanad — AI Customer Support & Service Desk Intelligence

Sanad is an AI-powered customer support and service desk platform designed to help support teams manage customer tickets, protect sensitive information, classify requests, retrieve relevant knowledge, and generate grounded responses.

The project uses a modular backend architecture built with FastAPI and integrates Retrieval-Augmented Generation (RAG) to provide knowledge-grounded answers with source citations.

## Core Features

### Backend & Ticket Management
- RESTful API built with FastAPI.
- Ticket creation and management.
- PostgreSQL database integration.
- Database migrations using Alembic.

### Authentication & Security
- User authentication and JWT-based access.
- Role-Based Access Control (RBAC).
- Admin and Support Agent roles.
- Audit logging.
- PII detection and redaction using Presidio.

### AI & Retrieval
- AI-based ticket classification.
- Knowledge Base ingestion and processing.
- Multilingual Arabic and English knowledge documents.
- Text chunking and embeddings using BGE-M3.
- Vector search using Qdrant.
- Sparse retrieval using BM25.
- Hybrid retrieval using Reciprocal Rank Fusion (RRF).
- RAG response generation using Groq.
- Source citation validation.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL, SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT, RBAC |
| AI / LLM | Groq |
| Embeddings | BGE-M3 |
| Vector Database | Qdrant |
| Sparse Retrieval | BM25 |
| Privacy | Microsoft Presidio |
| Testing | Pytest |
| Infrastructure | Docker Compose |

## Project Structure

```text
Sanad/
├── app/
│   ├── api/
│   ├── core/
│   ├── database/
│   ├── knowledge_base/
│   ├── retrieval/
│   ├── schemas/
│   ├── security/
│   └── services/
├── data/
│   └── knowledge_base/
│       ├── markdown/
│       └── structured/
├── migrations/
├── scripts/
├── tests/
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
└── README.md
```

## Current Development Status

The backend foundation, authentication and authorization, ticket management, audit logging, PII protection, ticket classification, knowledge-base processing, hybrid retrieval, and initial RAG response generation have been implemented.

The project is continuing toward the full AI agent workflow, including LangGraph orchestration and human-in-the-loop review and approval.

## Configuration

Create a local `.env` file based on `.env.example` and configure the required environment variables.

**Never commit real API keys, passwords, JWT secrets, or other credentials.**

## Running the Project

Setup and deployment instructions will be documented as the development and integration workflow is finalized.

## Project Goal

Build an intelligent customer support platform that combines secure ticket management, hybrid knowledge retrieval, grounded AI responses, and human-supervised AI actions.