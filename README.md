# E-commerce Platform

Multi-seller store: React (frontend) + FastAPI (backend) + MySQL.

## Setup (backend)
1. Create the database in MySQL:
   `CREATE DATABASE ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
2. `cd backend`
3. `python -m venv venv` then activate it
   (Windows: `venv\Scripts\activate`, Mac/Linux: `source venv/bin/activate`)
4. `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and fill in your MySQL password and a JWT secret
   (`python -c "import secrets; print(secrets.token_hex(32))"`)
6. `uvicorn app.main:app --reload`
7. Open http://localhost:8000/api/health and http://localhost:8000/docs

## Setup (frontend)
Added in Phase 7.
