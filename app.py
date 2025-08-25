from flask import Flask, render_template, redirect, url_for, flash, session, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from models import db, User, Course, Enrollment
from forms import RegisterForm, LoginForm

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize database and add sample courses
with app.app_context():
    db.create_all()
    if Course.query.count() == 0:
        db.session.add_all([
            Course(title="Python Basics", description="Learn Python from scratch."),
            Course(title="Flask Web Development", description="Build web apps with Flask."),
            Course(title="Data Science 101", description="Intro to Data Science.")
        ])
        db.session.commit()

@app.route("/")
def home():
    return redirect(url_for("login"))

# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        new_user = User(username=form.username.data, email=form.email.data, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password", "danger")
    return render_template("login.html", form=form)

# Dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", name=current_user.username)

# Courses
@app.route("/courses")
@login_required
def courses():
    all_courses = Course.query.all()
    return render_template("courses.html", courses=all_courses)

# Enroll in a course
@app.route("/enroll/<int:course_id>")
@login_required
def enroll(course_id):
    existing = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if existing:
        flash("You are already enrolled in this course.", "info")
    else:
        enrollment = Enrollment(user_id=current_user.id, course_id=course_id)
        db.session.add(enrollment)
        db.session.commit()
        flash("Successfully enrolled in course!", "success")
    return redirect(url_for("enrollments"))

# View Enrollments
@app.route("/enrollments")
@login_required
def enrollments():
    my_enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    return render_template("enrollments.html", enrollments=my_enrollments)

# Logout
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
