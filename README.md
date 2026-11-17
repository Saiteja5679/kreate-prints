# Kreate Prints — original design + full-stack integration

This build keeps the uploaded original `index.html` storefront as the customer-facing interface. It is served at `/storefront.html` inside the Next.js root route; the original source is also retained at `frontend/public/legacy-website-original.html`. The original visual design, catalog, cart drawer, T-shirt studio, banners, typography, colours and interactions are preserved.

## Stack
- Next.js 16 frontend (serves the original storefront and admin routes)
- FastAPI backend
- SQLAlchemy + SQLite locally / Neon PostgreSQL in production
- Orders saved before the WhatsApp handoff; no payment gateway

## Run on Windows
1. Extract this folder.
2. Run PowerShell: `Set-ExecutionPolicy -Scope Process Bypass` then `./start-local.ps1`.
3. Open http://localhost:3000 (storefront), http://localhost:8000/docs (API), http://localhost:3000/admin (order dashboard).
4. Backend local database: `backend/kreateprints_dev.db`; artwork uploads: `backend/uploads/`.

The backend seeds the 53 products from the original storefront. The original cart sends SKU, selected pack/finish, T-shirt size quantities and customization details to FastAPI. The order is saved first; only after successful persistence does the page open WhatsApp with the order number. Requested totals are stored as estimates and are subject to business confirmation.

## Configuration
- `backend/.env`: DATABASE_URL, WHATSAPP_NUMBER, ADMIN_API_KEY, UPLOAD_DIR, MAX_UPLOAD_MB.
- `frontend/.env.local`: NEXT_PUBLIC_API_URL is no longer required for the storefront; Next.js proxies `/api`, `/uploads` and `/health` using `BACKEND_URL` (default `http://127.0.0.1:8000`).
- For Neon, set `DATABASE_URL` to your Neon pooled PostgreSQL connection string.
- For production, replace local filesystem uploads with persistent object storage before deploying.

## Important
The original design is not rewritten in React. Next.js hosts the original HTML unchanged, with a small integration script to persist orders. This avoids another accidental redesign.
