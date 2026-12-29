# Glonetech Solutions Backend (Django + DRF + SimpleJWT)

This backend provides production-ready authentication, JWT tokens, forced first-login password reset, server-side RBAC permissions, and audit logging configured for an **online PostgreSQL database**.

## 1. Install Dependencies

From inside `backend/`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Configure Your Online Database

1. Copy `.env.example` to `.env`.
2. Set `DATABASE_URL` to your online PostgreSQL connection string (Supabase, Neon, Render, or Railway):
   ```
   DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DBNAME?sslmode=require
   ```
3. Set a strong random `DJANGO_SECRET_KEY`.
4. Add your deployed frontend URL to `CORS_ALLOWED_ORIGINS`.

## 3. Run Migrations & Seed Demo Accounts

```powershell
python manage.py makemigrations accounts
python manage.py migrate
python manage.py seed_users
```

## 4. Start the API Server

```powershell
python manage.py runserver
```

## Auth Endpoints

| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health/` | Public | Health check |
| `POST` | `/api/auth/login/` | Public | Returns JWT `access`, `refresh`, and `user` |
| `POST` | `/api/auth/refresh/` | Public | Rotates refresh token and returns new access token |
| `POST` | `/api/auth/logout/` | Auth | Blacklists refresh token and logs sign out |
| `GET` | `/api/auth/me/` | Auth | Returns current authenticated user and permissions |
| `POST` | `/api/auth/reset-password/` | Auth | Forced first-login password reset |
| `GET / POST` | `/api/auth/users/` | Admin | List or provision internal/client accounts |
| `GET / PATCH` | `/api/auth/permissions/` | Admin | Read or update RBAC permission matrix |
| `GET` | `/api/auth/audit-logs/` | Admin | Read auth and admin audit trail |
