# FastAPI Backend (Minimal, Basic Auth, PostgreSQL)

## Minimal Structure
- `main.py` (single file app)
- `requirements.txt`

## Requirements
- Python 3.10+
- PostgreSQL

## Setup
1. Create and activate venv
```
python -m venv .venv
. .venv/Scripts/activate
```
2. Install deps
```
pip install -r requirements.txt
```
3. Configure environment (optional)
```
# main.py reads DATABASE_URL from environment; default is:
# postgresql+psycopg://postgres:postgres@localhost:5432/postgres
$env:DATABASE_URL = "postgresql+psycopg://USER:PASS@HOST:PORT/DBNAME"
```
4. Run
```
uvicorn main:app --reload
```

## Auth
- Uses HTTP Basic for every request (no JWT, no sessions).
- Endpoints:
  - POST `/register` {"user_name","password"}
  - POST `/login` with Basic auth header
  - GET `/products/{place}` with Basic auth header

## Database Schema
- `users(user_name, password)` hashed with bcrypt
- `product_location_table(product_name, place)`
- `product_table(product_name, description, rating, budget, distance_from_user)`
