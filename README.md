# User Auth & Profile API

Flask REST API for registration, login, and profile management, secured with JWT.

## Stack

Flask + SQLAlchemy (SQLite) + PyJWT + bcrypt + pytest

## Setup

```bash
cd auth-api
python -m venv venv
venv\Scripts\activate  # mac source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then set a real JWT_SECRET
```

## Run

```bash
python run.py
```

Runs on `http://127.0.0.1:5000`.

## Run tests

```bash
python -m pytest tests/ -v
```

## Frontend (optional)

```bash
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500` (backend must be running too — CORS is enabled for this).

## API examples

```bash
# Register
curl -X POST http://127.0.0.1:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name": "Jay", "email": "jay@example.com", "password": "supersecret123"}'

# Login
curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "jay@example.com", "password": "supersecret123"}'

# Get profile
curl http://127.0.0.1:5000/profile/me -H "Authorization: Bearer <TOKEN>"

# Update profile
curl -X PUT http://127.0.0.1:5000/profile/me \
  -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" \
  -d '{"bio": "Backend dev learning JWT auth"}'
```

## Key design decisions

- **Passwords**: bcrypt-hashed, never stored/logged in plain text.
- **Identity**: always resolved from the JWT, never from a `user_id` in the request body.
- **Login errors**: generic message for both wrong password and unknown email, to avoid leaking which emails are registered.
- **Rate limiting**: 5 failed logins → 5-minute lockout per email, in-memory (would move to Redis for multi-instance production use).
- **Frontend token storage**: uses `localStorage` for simplicity; a production app would prefer an `httpOnly` cookie.
