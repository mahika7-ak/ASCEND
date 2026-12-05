from pathlib import Path
import sqlite3
import os

from flask import (
    Flask,
    request,
    jsonify,
    session,
    send_from_directory
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from pypdf import PdfReader

# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATABASE_PATH = BASE_DIR / "ascend.db"
UPLOAD_FOLDER = BASE_DIR / "uploads"

UPLOAD_FOLDER.mkdir(exist_ok=True)

print("Frontend path:", FRONTEND_DIR)
print("Frontend exists:", FRONTEND_DIR.exists())
print("Index exists:", (FRONTEND_DIR / "index.html").is_file())

# --------------------------------------------------
# FLASK CONFIGURATION
# --------------------------------------------------

app = Flask(
    __name__,
    static_folder=str(FRONTEND_DIR),
    static_url_path="/static"
)

app.secret_key = os.environ.get(
    "ASCEND_SECRET_KEY",
    "development-secret-change-before-deployment"
)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# --------------------------------------------------
# DATABASE HELPERS
# --------------------------------------------------

def get_db():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({
                "success": False,
                "message": "Please login first."
            }), 401

        return function(*args, **kwargs)

    return wrapper


# --------------------------------------------------
# FRONTEND ROUTES
# --------------------------------------------------

@app.route("/")
def home():
    if not (FRONTEND_DIR / "index.html").is_file():
        return "index.html not found inside backend/frontend", 404

    return send_from_directory(str(FRONTEND_DIR), "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    requested_file = FRONTEND_DIR / filename

    if requested_file.is_file():
        return send_from_directory(str(FRONTEND_DIR), filename)

    return jsonify({
        "success": False,
        "message": "File not found"
    }), 404


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/api/health")
def health():
    return jsonify({
        "success": True,
        "message": "Ascend backend is running!"
    })


# --------------------------------------------------
# REGISTRATION
# --------------------------------------------------

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "success": False,
            "message": "All fields are required."
        }), 400

    if "@" not in email or len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Enter a valid email and password of at least 8 characters."
        }), 400

    try:
        with get_db() as db:
            cursor = db.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password))
            )
            user_id = cursor.lastrowid

            db.execute(
                "INSERT INTO profiles (user_id) VALUES (?)",
                (user_id,)
            )

        return jsonify({
            "success": True,
            "message": "Registration successful!"
        })

    except sqlite3.IntegrityError:
        return jsonify({
            "success": False,
            "message": "Email already registered."
        }), 409

    except sqlite3.Error:
        app.logger.exception("Registration database error")
        return jsonify({
            "success": False,
            "message": "Database error during registration."
        }), 500


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    with get_db() as db:
        user = db.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

    if not user or not check_password_hash(user["password"], password):
        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    session["user_id"] = user["id"]

    return jsonify({
        "success": True,
        "message": "Login successful!",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    })


# --------------------------------------------------
# LOGOUT AND CURRENT USER
# --------------------------------------------------

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "success": True,
        "message": "Logged out successfully."
    })


@app.route("/api/me")
@login_required
def current_user():
    with get_db() as db:
        user = db.execute(
            "SELECT id, name, email FROM users WHERE id = ?",
            (session["user_id"],)
        ).fetchone()

    if not user:
        session.clear()
        return jsonify({"success": False}), 401

    return jsonify({
        "success": True,
        "user": dict(user)
    })


# --------------------------------------------------
# PROFILE
# --------------------------------------------------

@app.route("/api/profile", methods=["GET", "POST"])
@login_required
def profile():
    user_id = session["user_id"]

    if request.method == "GET":
        with get_db() as db:
            result = db.execute(
                "SELECT * FROM profiles WHERE user_id = ?",
                (user_id,)
            ).fetchone()

        if not result:
            return jsonify({"success": False, "message": "Profile not found."}), 404

        return jsonify({"success": True, "profile": dict(result)})

    data = request.get_json(silent=True) or {}

    skills = data.get("skills", [])
    interests = data.get("interests", [])

    if isinstance(skills, list):
        skills = ",".join(skills)

    if isinstance(interests, list):
        interests = ",".join(interests)

    with get_db() as db:
        db.execute("""
            UPDATE profiles
            SET college = ?, branch = ?, year = ?, skills = ?, interests = ?
            WHERE user_id = ?
        """, (
            data.get("college", ""),
            data.get("branch", ""),
            data.get("year") or None,
            skills,
            interests,
            user_id
        ))

    return jsonify({
        "success": True,
        "message": "Profile saved successfully."
    })


# --------------------------------------------------
# PDF RESUME UPLOAD
# --------------------------------------------------

@app.route("/api/resume", methods=["POST"])
@login_required
def upload_resume():
    if "resume" not in request.files:
        return jsonify({
            "success": False,
            "message": "Please select a PDF file."
        }), 400

    file = request.files["resume"]

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({
            "success": False,
            "message": "Only PDF files are accepted."
        }), 400

    try:
        reader = PdfReader(file)

        if len(reader.pages) > 20:
            return jsonify({
                "success": False,
                "message": "PDF must contain 20 pages or fewer."
            }), 400

        resume_text = " ".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        known_skills = [
            "python", "java", "c", "c++",
            "html", "css", "javascript",
            "sql", "mysql", "machine learning",
            "data science", "flask", "react"
        ]

        extracted_skills = [
            skill for skill in known_skills
            if skill in resume_text.lower()
        ]

        return jsonify({
            "success": True,
            "message": "Resume analyzed successfully.",
            "extracted_skills": extracted_skills
        })

    except Exception:
        app.logger.exception("Resume processing error")
        return jsonify({
            "success": False,
            "message": "Unable to read this PDF."
        }), 400


# --------------------------------------------------
# QUIZ
# --------------------------------------------------

@app.route("/api/quiz")
@login_required
def quiz():
    skill = request.args.get("skill", "Python")

    with get_db() as db:
        questions = db.execute(
            """
            SELECT id, skill, question, option_a, option_b,
                   option_c, option_d
            FROM quiz_questions
            WHERE skill = ?
            """,
            (skill,)
        ).fetchall()

    return jsonify({
        "success": True,
        "skill": skill,
        "questions": [dict(q) for q in questions]
    })


# --------------------------------------------------
# OPPORTUNITIES AND MATCHES
# --------------------------------------------------

@app.route("/api/opportunities")
@login_required
def opportunities():
    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM opportunities"
        ).fetchall()

    return jsonify({
        "success": True,
        "opportunities": [dict(row) for row in rows]
    })


@app.route("/api/matches")
@login_required
def matches():
    try:
        from matching import calculate_match

        with get_db() as db:
            profile_data = db.execute(
                "SELECT * FROM profiles WHERE user_id = ?",
                (session["user_id"],)
            ).fetchone()

            opportunities_data = db.execute(
                "SELECT * FROM opportunities"
            ).fetchall()

        if not profile_data:
            return jsonify({
                "success": False,
                "message": "Please complete your profile."
            }), 400

        result = calculate_match(
            dict(profile_data),
            [dict(item) for item in opportunities_data]
        )

        return jsonify({
            "success": True,
            "matches": result
        })

    except Exception:
        app.logger.exception("Matching error")
        return jsonify({
            "success": False,
            "message": "Unable to calculate matches."
        }), 500


# --------------------------------------------------
# APPLICATION START
# --------------------------------------------------

if __name__ == "__main__":
    print("\nStarting ASCEND...")
    print("Website: http://127.0.0.1:5000/")
    print("Health:  http://127.0.0.1:5000/api/health\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )