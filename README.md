# AI Customer Feedback Analyzer

End-to-end customer feedback ingestion, NLP analysis (preprocessing, sentiment cascade, theme clustering, urgency & anomaly alerting), FastAPI backend, and Streamlit dashboard.

## Project Structure

- `backend/` — FastAPI application, SQLAlchemy models, PostgreSQL + pgvector setup, workers, and data connectors
- `nlp/` — Preprocessing, sentiment analysis cascade, SBERT theme clustering, and alerting modules
- `dashboard/` — Multi-page Streamlit application and UI components
- `data/` — Sample, raw (gitignored), consolidated (gitignored), and gold-label datasets
- `tests/` — Backend tests, NLP tests, and UAT checklist
- `scripts/` — Dataset collection utilities
- `docs/` — Reports, architecture diagrams, screenshots, and demo script

## Quick Start

1. Copy `.env.example` to `.env` and fill in your environment variables.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Or run with Docker Compose:
   ```bash
   docker-compose up --build
   ```
