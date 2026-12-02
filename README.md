# Product Search for a Marketplace using Vector DB

Semantic product search using PostgreSQL + pgvector, FastAPI and Streamlit.

## Features
- Natural-language search by meaning, not keywords
- Price extraction from query ("under 500")
- Category and price filters in the same SQL query
- HNSW index for fast nearest-neighbour search

## Tech Stack
PostgreSQL (Supabase), pgvector, sentence-transformers, FastAPI, Streamlit

## Setup
1. `python -m venv venv` and activate it
2. `pip install -r requirements.txt`
3. Create `.env` with `DATABASE_URL`
4. `cd backend` then `python setup_db.py`, `python generate_data.py`, `python load_data.py`
5. `uvicorn main:app --reload`
6. In a new terminal: `streamlit run frontend/app.py`

## Architecture
Query -> embedding model -> pgvector cosine search (with filters) -> ranked results