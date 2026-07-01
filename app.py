from dotenv import load_dotenv
load_dotenv()
import os
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask_dance.contrib.google import make_google_blueprint, google
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature

from models.resume_parser import extract_resume_text
from models.speech_to_text import get_audio_text
from models.answer_evaluator import evaluate_answer
from models.emotion_detector import detect_emotion
from models.feedback_generator import generate_feedback
from models.report_generator import generate_report
from models.question_selector import (
    get_technical_questions,
    get_behavioral_questions,
    get_company_questions
)

from database.db import (
    create_table,
    create_user,
    get_user_by_email,
    update_password,
    insert_session
)

from database.progress_tracker import plot_progress

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# ======================
# MAIL CONFIGURATION
# ======================
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")

mail = Mail(app)
serializer = URLSafeTimedSerializer(app.secret_key)

# ======================
# GOOGLE LOGIN
# ======================
google_bp = make_google_blueprint(
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    scope=[
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile"
    ]
)

app.register_blueprint(
    google_bp,
    url_prefix="/login"
)

# ======================
# FOLDERS
# ======================
UPLOAD_FOLDER = "static/uploads/resumes"
FACE_FOLDER = "static/uploads/face_images"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["FACE_FOLDER"] = FACE_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(FACE_FOLDER, exist_ok=True)

create_table()

# ======================
# HOME
# ======================
@app.route("/")
def home():
    if "username" not in session:
        return redirect("/login")
    return render_template("index.html", username=session["username"])


# ======================
# SIGNUP
# ======================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        create_user(username, email, password)

        return redirect("/login")

    return render_template("signup.html")


# ======================
# LOGIN
# ======================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = get_user_by_email(email)

        if user and check_password_hash(user[3], password):
            session["username"] = user[1]
            session["email"] = user[2]
            return redirect("/")

    return render_template("login.html")


# ======================
# GOOGLE LOGIN
# ======================
@app.route("/google_login")
def google_login():
    if not google.authorized:
        return redirect("/login/google")

    resp = google.get("/oauth2/v2/userinfo")

    if resp.ok:
        user_info = resp.json()

        email = user_info["email"]
        name = user_info["name"]

        existing_user = get_user_by_email(email)

        if not existing_user:
            create_user(name, email, generate_password_hash("google_auth"))

        session["username"] = name
        session["email"] = email

    return redirect("/")


# ======================
# FORGOT PASSWORD
# ======================
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"]

        user = get_user_by_email(email)

        if user:
            token = serializer.dumps(email, salt="password-reset")

            reset_link = url_for(
                "reset_password",
                token=token,
                _external=True
            )

            msg = Message(
                "Password Reset - InterviewIQ",
                sender=app.config["MAIL_USERNAME"],
                recipients=[email]
            )

            msg.body = f"""
Click this link to reset your password:

{reset_link}

This link expires in 5 minutes.
"""

            mail.send(msg)

            return "Reset link sent successfully."

        return "Email not found."

    return render_template("forgot_password.html")


# ======================
# RESET PASSWORD
# ======================
@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        email = serializer.loads(
            token,
            salt="password-reset",
            max_age=300
        )

    except SignatureExpired:
        return "Reset link expired."

    except BadSignature:
        return "Invalid reset link."

    if request.method == "POST":
        new_password = generate_password_hash(
            request.form["password"]
        )

        update_password(email, new_password)

        return redirect("/login")

    return render_template("reset_password.html")


# ======================
# LOGOUT
# ======================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ======================
# UPLOAD RESUME
# ======================
@app.route("/upload_resume", methods=["GET", "POST"])
def upload_resume():
    if "username" not in session:
        return redirect("/login")

    if request.method == "POST":
        file = request.files["resume"]

        if file:
            filepath = os.path.join(
                app.config["UPLOAD_FOLDER"],
                file.filename
            )

            file.save(filepath)

            resume_text = extract_resume_text(filepath)

            return render_template(
                "select_role.html",
                resume_text=resume_text
            )

    return render_template("upload_resume.html")


# ======================
# START INTERVIEW
# ======================
@app.route("/start_interview", methods=["POST"])
def start_interview():
    if "username" not in session:
        return redirect("/login")

    role = request.form["role"]
    company = request.form["company"]

    technical_questions = get_technical_questions(role)
    behavioral_questions = get_behavioral_questions()
    company_questions = get_company_questions(company, role)

    all_questions = (
        technical_questions[:2] +
        behavioral_questions[:2] +
        company_questions[:2]
    )

    return render_template(
        "interview.html",
        questions=all_questions,
        role=role,
        company=company
    )


# ======================
# SUBMIT ANSWERS
# ======================
@app.route("/submit_answer", methods=["POST"])
def submit_answer():
    if "username" not in session:
        return redirect("/login")

    role = request.form["role"]
    company = request.form["company"]

    emotion = "Neutral"

    image = request.files.get("face_image")

    if image and image.filename != "":
        image_path = os.path.join(
            app.config["FACE_FOLDER"],
            image.filename
        )

        image.save(image_path)
        emotion = detect_emotion(image_path)

    all_feedback = []

    for i in range(1, 7):
        question = request.form.get(f"question{i}")
        correct_answer = request.form.get(f"correct_answer{i}")
        typed_answer = request.form.get(f"user_answer{i}")
        use_speech = request.form.get(f"use_speech{i}")

        if use_speech == "yes" and (not typed_answer or typed_answer.strip() == ""):
            user_answer = get_audio_text()
        else:
            user_answer = typed_answer

        if question and user_answer:
            score = evaluate_answer(user_answer, correct_answer)

            feedback = generate_feedback(score, user_answer, emotion)

            insert_session(
                session["username"],
                role,
                company,
                question,
                user_answer,
                score,
                emotion
            )

            all_feedback.append({
                "question": question,
                "answer": user_answer,
                "score": score,
                "communication": feedback["communication"],
                "confidence": emotion
            })

    plot_progress()
    generate_report(all_feedback)

    return render_template(
        "result.html",
        feedback_list=all_feedback
    )


# ======================
# DASHBOARD
# ======================
@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect("/login")

    conn = sqlite3.connect("sessions.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*), AVG(score), MAX(score), MIN(score)
        FROM sessions
        WHERE username = ?
    """, (session["username"],))

    data = cursor.fetchone()
    conn.close()

    return render_template(
        "dashboard.html",
        total_sessions=data[0],
        avg_score=round(data[1], 2) if data[1] else 0,
        best_score=data[2] if data[2] else 0,
        lowest_score=data[3] if data[3] else 0
    )


if __name__ == "__main__":
    app.run(debug=True)
