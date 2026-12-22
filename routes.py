from datetime import date, timedelta, timezone
from zoneinfo import ZoneInfo, available_timezones

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from models import StudySession, Task, User, UserProfile, db, utcnow

bp = Blueprint("main", __name__)
PRIORITIES = ("low", "medium", "high")


def aware(dt):  # SQLite drops timezone info; stored values are UTC
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def local(dt):
    return aware(dt).astimezone(ZoneInfo(current_user.profile.timezone))


def text(name, limit):
    return request.form.get(name, "").strip()[:limit]


def mine(model, item_id):  # 404 for other students' records
    return model.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()


def stats():
    done_sessions = [s for s in current_user.sessions if s.ended_at]
    per_day, subjects = {}, {}
    for s in done_sessions:
        day = local(s.started_at).date()
        per_day[day] = per_day.get(day, 0) + s.duration_seconds
        subjects[s.subject] = subjects.get(s.subject, 0) + s.duration_seconds
    today = local(utcnow()).date()
    days = [today - timedelta(n) for n in range(13, -1, -1)]
    hours = [round(per_day.get(d, 0) / 3600, 2) for d in days]
    day, streak = (today if per_day.get(today) else today - timedelta(1)), 0
    while per_day.get(day):
        streak, day = streak + 1, day - timedelta(1)
    completed = sum(1 for t in current_user.tasks if t.completed_at)
    total_tasks = len(current_user.tasks)
    goal = current_user.profile.daily_goal_minutes * 60
    daily = min(100, round(per_day.get(today, 0) * 100 / goal))
    weekly = min(100, round(sum(per_day.get(d, 0) for d in days[-7:]) * 100 / (goal * 7)))
    task_rate = round(completed * 100 / total_tasks) if total_tasks else 0
    return dict(
        total=round(sum(per_day.values()) / 3600, 2), completed=completed,
        pending=total_tasks - completed, streak=streak, daily=daily, weekly=weekly,
        score=round((weekly + task_rate) / 2),
        labels=[d.strftime("%d %b") for d in days], hours=hours,
        subjects=list(subjects), subject_hours=[round(v / 3600, 2) for v in subjects.values()],
        weeks=[(f"{days[i].strftime('%d %b')} to {days[i + 6].strftime('%d %b')}", round(sum(hours[i:i + 7]), 2)) for i in (7, 0)],
    )


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email = text("name", 100), text("email", 255).lower()
        password = request.form.get("password", "")
        if not name or "@" not in email or len(password) < 8:
            flash("Enter your name, a valid email and a password of 8+ characters.")
        elif User.query.filter_by(email=email).first():
            flash("That email is already registered.")
        else:
            user = User(email=email, profile=UserProfile(full_name=name))
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("main.dashboard"))
    return render_template("auth.html", register=True)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=text("email", 255).lower()).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(url_for("main.dashboard"))
        flash("Wrong email or password.")
    return render_template("auth.html", register=False)


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.login"))


@bp.get("/")
@login_required
def dashboard():
    return render_template("dashboard.html", s=stats())


@bp.route("/tasks", methods=["GET", "POST"])
@bp.route("/tasks/<int:task_id>", methods=["GET", "POST"])
@login_required
def tasks(task_id=None):
    task = mine(Task, task_id) if task_id else None
    if request.method == "POST":
        title, priority, raw = text("title", 150), request.form.get("priority"), request.form.get("deadline")
        try:
            deadline = date.fromisoformat(raw) if raw else None
        except ValueError:
            abort(400)
        if not title or priority not in PRIORITIES:
            flash("A task needs a title and a valid priority.")
        else:
            item = task or Task(user_id=current_user.id)
            item.title, item.priority, item.deadline = title, priority, deadline
            item.description = text("description", 1000)
            db.session.add(item)
            db.session.commit()
            flash("Task saved.")
            return redirect(url_for("main.tasks"))
    status, wanted = request.args.get("status"), request.args.get("priority")
    query = Task.query.filter_by(user_id=current_user.id)
    if status == "pending":
        query = query.filter(Task.completed_at.is_(None))
    if status == "completed":
        query = query.filter(Task.completed_at.is_not(None))
    if wanted in PRIORITIES:
        query = query.filter_by(priority=wanted)
    return render_template("tasks.html", task=task, items=query.order_by(Task.deadline, Task.id).all(),
                           status=status, wanted=wanted, priorities=PRIORITIES)


@bp.post("/tasks/<int:task_id>/<action>")
@login_required
def task_action(task_id, action):
    task = mine(Task, task_id)
    if action == "toggle":
        task.completed_at = None if task.completed_at else utcnow()
    elif action == "delete":
        db.session.delete(task)
    else:
        abort(404)
    db.session.commit()
    return redirect(url_for("main.tasks"))


@bp.route("/study", methods=["GET", "POST"])
@login_required
def study():
    query = StudySession.query.filter_by(user_id=current_user.id)
    active = query.filter(StudySession.ended_at.is_(None)).first()
    if request.method == "POST":
        if active:  # the same button stops the running session
            active.ended_at = utcnow()
            active.duration_seconds = int((active.ended_at - aware(active.started_at)).total_seconds())
        elif text("subject", 100):
            db.session.add(StudySession(user_id=current_user.id, subject=text("subject", 100)))
        else:
            flash("Enter a subject first.")
        db.session.commit()
        return redirect(url_for("main.study"))
    history = query.filter(StudySession.ended_at.is_not(None)).order_by(StudySession.started_at.desc()).limit(30).all()
    elapsed = int((utcnow() - aware(active.started_at)).total_seconds()) if active else 0
    return render_template("study.html", active=active, elapsed=elapsed, history=history, local=local, s=stats())


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    p = current_user.profile
    zones = sorted(available_timezones())
    if request.method == "POST":
        goal, zone = request.form.get("goal", type=int), request.form.get("timezone")
        if not text("name", 100) or not goal or not 10 <= goal <= 960 or zone not in zones:
            flash("Check your name, goal (10 to 960 minutes) and timezone.")
        else:
            p.full_name, p.course = text("name", 100), text("course", 100)
            p.daily_goal_minutes, p.timezone = goal, zone
            db.session.commit()
            flash("Profile updated.")
            return redirect(url_for("main.profile"))
    return render_template("profile.html", p=p, zones=zones, s=stats())
