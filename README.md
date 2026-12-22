# Student Focus & Productivity Tracker
Flask, SQLAlchemy, SQLite/PostgreSQL and Chart.js. Tasks, study sessions, Pomodoro timer and analytics.

## Run locally (Windows PowerShell)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    python -c "import secrets; print(secrets.token_hex(32))"   # paste into .env as SECRET_KEY
    python -m pytest
    python app.py
Open http://127.0.0.1:5000. macOS/Linux: `source venv/bin/activate` and `cp`.

## Push to GitHub
On github.com click **+ > New repository**, name it, and leave it empty. Then:

    git init
    git add .
    git commit -m "Student focus tracker"
    git branch -M main
    git remote add origin https://github.com/YOUR_NAME/student-focus-productivity-tracker.git
    git push -u origin main

## Database (Neon)
Sign up at neon.com, create a project, click **Connect** and copy the connection string.

## Deploy (Render)
**New > Web Service**, connect the repository, then set:
- Language: Python 3
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn "app:create_app()"`
- Instance Type: Free
- Environment variables: `SECRET_KEY` (new random value), `DATABASE_URL` (Neon string)

Click **Deploy**. Check `/health`, then register and try every page. If it fails, read the **Logs** tab.

## Limitations
- Schema changes need a migration tool (e.g. Flask-Migrate).
- No password reset or login rate limiting.
