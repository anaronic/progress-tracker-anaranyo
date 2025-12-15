from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
import os

app = Flask(__name__)

# --- ABSOLUTE PATH (Windows + Flask safe) ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

# Ensure instance folder exists
os.makedirs(INSTANCE_DIR, exist_ok=True)

DB_PATH = os.path.join(INSTANCE_DIR, "rwik.db")

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(200))
    date_created = db.Column(
        db.DateTime,
        default=datetime.now
    )

    def __repr__(self):
        return f"<Progress {self.id}: {self.name}>"

@app.route("/")
def dashboard():
    allProg = Progress.query.order_by(Progress.date_created.desc()).all()

    # card metrics
    total_entries = len(allProg)
    today_entries = Progress.query.filter(
        Progress.date_created >= datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
    ).count()

    return render_template(
        "index.html",
        allProg=allProg,
        total_entries=total_entries,
        today_entries=today_entries
    )

@app.route("/add-task", methods=["POST"])
def add_task():
    name = request.form.get("task")
    category = request.form.get("category")

    new_prog = Progress(
        name=name,
        description=category
    )

    db.session.add(new_prog)
    db.session.commit()

    return redirect(url_for("dashboard"))

@app.route("/tasks")
def tasks():
    allProg = Progress.query.order_by(Progress.date_created.desc()).all()
    return render_template("tasks.html", allProg=allProg)


@app.route("/stats")
def stats():
    allProg = Progress.query.all()

    total_entries = len(allProg)

    today_entries = Progress.query.filter(
        Progress.date_created >= datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
    ).count()

    unique_categories = len(set(p.description for p in allProg if p.description))

    return render_template(
        "stats.html",
        total_entries=total_entries,
        today_entries=today_entries,
        unique_categories=unique_categories
    )

@app.route("/delete/<int:id>", methods=["POST"])
def delete_task(id):
    prog = Progress.query.get_or_404(id)
    db.session.delete(prog)
    db.session.commit()
    return redirect(url_for("tasks"))


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_task(id):
    prog = Progress.query.get_or_404(id)

    if request.method == "POST":
        prog.name = request.form.get("task")
        prog.description = request.form.get("category")
        db.session.commit()
        return redirect(url_for("tasks"))

    return render_template("edit.html", prog=prog)



if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()
