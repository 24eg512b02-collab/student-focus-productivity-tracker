# Student Focus & Productivity Tracker

A web-based productivity application designed to help students manage their daily tasks, track study sessions, maintain focus and analyze their productivity.

## Live Demo
https://student-focus-productivity-tracker.onrender.com

## GitHub Repository
https://github.com/24eg512b02-collab/student-focus-productivity-tracker

## Technologies Used
- Python
- Flask
- SQLAlchemy
- Neon PostgreSQL
- HTML and CSS
- JavaScript
- Chart.js
- Render

## Main Features
- User registration and login
- Personal task management
- Study session tracking
- Pomodoro timer for focused study
- Productivity analytics and charts
- Database-backed data storage

## Database
The application uses PostgreSQL hosted on Neon to store user accounts, profiles, tasks and study session information.

## Deployment
- Source code hosted on GitHub.
- Flask application deployed using Render.
- PostgreSQL database hosted on Neon.

## Run Locally

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

Open http://127.0.0.1:5000.

## Future Improvements
- Password reset functionality.
- Login rate limiting.
- Database schema migrations using Flask-Migrate.
- Additional productivity reports.
