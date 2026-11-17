# Kreate Prints API

FastAPI + SQLAlchemy + PostgreSQL (Neon). Local SQLite is used automatically only when DATABASE_URL is omitted.

## Run locally
1. `python -m venv venv` and activate it.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env`; For a local demo, keep the SQLite URL. For Neon, replace DATABASE_URL with the pooled PostgreSQL connection string and replace ADMIN_API_KEY.
4. `python seed_products.py`
5. `uvicorn app.main:app --reload --port 8000`
6. Open `http://localhost:8000/docs`.

## Production notes
- Set a strong ADMIN_API_KEY and restrict admin API access at the hosting/network layer. This starter uses a shared API key, not user accounts or role-based sessions.
- Local `/uploads` storage is for development only. Configure durable object storage (Cloudinary/S3/R2) before production; ephemeral application disks can be erased on redeploy.
- Configure HTTPS, backups, rate limiting, monitoring, and database migrations before accepting live orders.
- Prices are recalculated from the database at order creation; browser-submitted prices are never trusted.
