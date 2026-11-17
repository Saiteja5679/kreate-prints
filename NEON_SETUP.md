# Neon setup (one-time account step)

1. Create a project in Neon named `kreate-prints-db`.
2. In the Neon dashboard, open **Connect** and choose the pooled connection string for PostgreSQL.
3. In `backend/.env`, replace the SQLite `DATABASE_URL` with the Neon connection string. Ensure the SQLAlchemy driver prefix is `postgresql+psycopg://` (if Neon provides `postgresql://`, change only the prefix).
4. Set a long random `ADMIN_API_KEY` and confirm `WHATSAPP_NUMBER` is the business number with country code, digits only (for India, `91` + 10-digit number).
5. Restart the backend and run `python seed_products.py` once. The API creates the initial schema on startup.

Do not share the connection string or admin key in chat, screenshots, Git commits, or the frontend `.env.local`. Put production secrets in the backend hosting provider's secret/environment settings.

For production, replace local `backend/uploads` storage with durable object storage. The included local upload endpoint is only a development implementation.
