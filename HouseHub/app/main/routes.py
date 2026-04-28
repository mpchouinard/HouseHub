import sqlalchemy as sqla
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.main import main_blueprint as bp_main
from app.main.models import House, Roomie, Chore, Supply, Issue
from datetime import date as date


@bp_main.route("/", methods=["GET"])
def home():
    return redirect(url_for("main.household_dashboard", code="apt101"))


@bp_main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return redirect(url_for("main.household_dashboard", code="apt101"))

    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    if not username:
        return redirect(url_for("main.household_dashboard", code="apt101"))

    house = db.session.scalar(
        sqla.select(House).where(House.code == "apt101")
    )

    user = db.session.scalar(
        sqla.select(Roomie).where(Roomie.username == username)
    )

    if user:
        existing_pw = user.password or ""
        if existing_pw == "" or existing_pw == password:
            login_user(user)
            return redirect(url_for("main.household_dashboard", code="apt101"))
        else:
            flash("Incorrect password for that name.")
            return redirect(url_for("main.household_dashboard", code="apt101"))

    new_user = Roomie(username=username, password=password, house=house)
    db.session.add(new_user)
    db.session.commit()
    login_user(new_user)
    return redirect(url_for("main.household_dashboard", code="apt101"))


@bp_main.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.household_dashboard", code="apt101"))


@bp_main.route("/house/<code>", methods=["GET"])
def household_dashboard(code):
    household = db.session.scalar(
        sqla.select(House).where(House.code == code)
    )

    if household is None:
        return render_template("404error.html"), 404

    attention_chores = household.chores
    all_supplies = household.supplies

    all_issues = sorted(
        household.issues,
        key=lambda i: (i.status != "open", -(i.created_at.timestamp() if i.created_at else 0)),
    )

    if current_user.is_authenticated:
        user_chores = [
            chore for chore in household.chores
            if chore.assigned_roomie_id == current_user.id and chore.status != "complete"
        ]
    else:
        user_chores = []

    return render_template(
        "dashboard.html",
        title="Dashboard",
        household=household,
        household_code=code,
        attention_chores=attention_chores,
        user_chores=user_chores,
        all_supplies=all_supplies,
        all_issues=all_issues,
        now_date=date.today(),
    )


@bp_main.route("/house/<code>/update-chore-status/<int:chore_id>", methods=["POST"])
@login_required
def update_chore_status(code, chore_id):
    household = db.session.scalar(
        sqla.select(House).where(House.code == code)
    )

    if household is None:
        return render_template("404error.html"), 404

    chore = db.session.get(Chore, chore_id)

    if chore is None or chore.house_id != household.id:
        return render_template("404error.html"), 404

    if chore.assigned_roomie_id != current_user.id:
        return redirect(url_for("main.household_dashboard", code=code))

    new_status = request.form.get("status")
    allowed_statuses = {"todo", "in_progress", "complete"}

    if new_status not in allowed_statuses:
        return redirect(url_for("main.household_dashboard", code=code))

    chore.status = new_status
    db.session.commit()
    flash(f"{chore.title} updated to {new_status.replace('_', ' ').title()}.")

    return redirect(url_for("main.household_dashboard", code=code))


@bp_main.route("/house/<code>/add-chore", methods=["POST"])
@login_required
def add_chore(code):
    household = db.session.scalar(
        sqla.select(House).where(House.code == code)
    )

    if household is None:
        return render_template("404error.html"), 404

    title = (request.form.get("title") or "").strip()
    assignee_id_raw = request.form.get("assigned_roomie_id") or ""
    due_date_raw = (request.form.get("due_date") or "").strip()

    if not title:
        return redirect(url_for("main.household_dashboard", code=code))

    assigned_roomie = None
    if assignee_id_raw:
        try:
            assignee_id = int(assignee_id_raw)
        except ValueError:
            return redirect(url_for("main.household_dashboard", code=code))

        candidate = db.session.get(Roomie, assignee_id)
        if candidate is None or candidate.house_id != household.id:
            return redirect(url_for("main.household_dashboard", code=code))
        assigned_roomie = candidate

    due_date = None
    if due_date_raw:
        try:
            due_date = datetime.strptime(due_date_raw, "%Y-%m-%d").date()
        except ValueError:
            due_date = None

    chore = Chore(
        title=title[:100],
        status="todo",
        house=household,
        assigned_roomie=assigned_roomie,
        due_date=due_date,
    )
    db.session.add(chore)
    db.session.commit()

    who = assigned_roomie.username if assigned_roomie else "no one"
    flash(f'Chore "{chore.title}" added (assigned to {who}).')

    return redirect(url_for("main.household_dashboard", code=code))


@bp_main.route("/house/<code>/update-supply-status/<int:supply_id>", methods=["POST"])
@login_required
def update_supply_status(code, supply_id):
    household = db.session.scalar(
        sqla.select(House).where(House.code == code)
    )

    if household is None:
        return render_template("404error.html"), 404

    supply = db.session.get(Supply, supply_id)

    if supply is None or supply.house_id != household.id:
        return render_template("404error.html"), 404

    new_status = request.form.get("status")
    allowed_statuses = {"ok", "low", "out"}

    if new_status not in allowed_statuses:
        return redirect(url_for("main.household_dashboard", code=code))

    supply.status = new_status
    db.session.commit()
    flash(f"{supply.name} updated to {new_status.title()}.")

    return redirect(url_for("main.household_dashboard", code=code))


@bp_main.route("/house/<code>/report-issue", methods=["POST"])
@login_required
def report_issue(code):
    household = db.session.scalar(
        sqla.select(House).where(House.code == code)
    )

    if household is None:
        return render_template("404error.html"), 404

    title = (request.form.get("title") or "").strip()
    description = (request.form.get("description") or "").strip()

    if not title:
        return redirect(url_for("main.household_dashboard", code=code))

    issue = Issue(
        title=title[:200],
        description=description[:500] if description else None,
        status="open",
        house=household,
        reporter=current_user,
    )
    db.session.add(issue)
    db.session.commit()
    flash(f'Issue "{issue.title}" reported.')

    return redirect(url_for("main.household_dashboard", code=code))


@bp_main.route("/house/<code>/update-issue-status/<int:issue_id>", methods=["POST"])
@login_required
def update_issue_status(code, issue_id):
    household = db.session.scalar(
        sqla.select(House).where(House.code == code)
    )

    if household is None:
        return render_template("404error.html"), 404

    issue = db.session.get(Issue, issue_id)

    if issue is None or issue.house_id != household.id:
        return render_template("404error.html"), 404

    new_status = request.form.get("status")
    allowed_statuses = {"open", "resolved"}

    if new_status not in allowed_statuses:
        return redirect(url_for("main.household_dashboard", code=code))

    issue.status = new_status
    db.session.commit()
    flash(f'Issue "{issue.title}" marked as {new_status}.')

    return redirect(url_for("main.household_dashboard", code=code))