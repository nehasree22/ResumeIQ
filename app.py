from flask import Flask, render_template, request
import os
from PyPDF2 import PdfReader

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Skills database
SKILL_DB = [
    "python",
    "flask",
    "sql",
    "linux",
    "networking",
    "html",
    "css",
    "docker",
    "aws",
    "javascript",
    "git",
    "github"
]

# Job roles database
ROLE_DB = {
    "Cyber Security Analyst": [
        "linux",
        "networking",
        "python"
    ],

    "Backend Developer": [
        "python",
        "flask",
        "sql",
        "git"
    ],

    "Frontend Developer": [
        "html",
        "css",
        "javascript"
    ],

    "Data Analyst": [
        "python",
        "sql"
    ]
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    if "resume" not in request.files:
        return "No file selected"

    file = request.files["resume"]

    if file.filename == "":
        return "No file selected"

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        file.filename
    )

    file.save(filepath)

    # ---------------------------
    # READ PDF
    # ---------------------------

    text = ""

    try:
        reader = PdfReader(filepath)

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text.lower()

    except Exception as e:
        return f"Error reading PDF: {e}"

    # ---------------------------
    # SKILL DETECTION
    # ---------------------------

    found_skills = []
    missing_skills = []

    for skill in SKILL_DB:

        if skill in text:
            found_skills.append(skill)

        else:
            missing_skills.append(skill)

    # ---------------------------
    # ATS SCORE
    # ---------------------------

    score = int(
        (len(found_skills) / len(SKILL_DB)) * 100
    )

    # ---------------------------
    # ROLE MATCHING
    # ---------------------------

    roles = {}

    for role, skills in ROLE_DB.items():

        match = len(
            set(skills).intersection(
                set(found_skills)
            )
        )

        role_score = int(
            (match / len(skills)) * 100
        )

        roles[role] = role_score

    # ---------------------------
    # AI FEEDBACK
    # ---------------------------

    feedback = []

    if "python" in found_skills:
        feedback.append(
            "Strong Python foundation detected."
        )

    if "flask" in found_skills:
        feedback.append(
            "Backend development skills identified."
        )

    if "git" not in found_skills:
        feedback.append(
            "Learning Git can improve software development workflows."
        )

    if "docker" not in found_skills:
        feedback.append(
            "Learning Docker can improve deployment and DevOps readiness."
        )

    if "aws" not in found_skills:
        feedback.append(
            "Adding AWS knowledge can improve cloud-related opportunities."
        )

    if score >= 80:
        feedback.append(
            "Excellent resume profile for technical roles."
        )

    elif score >= 60:
        feedback.append(
            "Good resume. Adding a few more in-demand skills can boost your ATS score."
        )

    else:
        feedback.append(
            "Consider adding more technical skills and projects."
        )

    return render_template(
        "result.html",
        score=score,
        found_skills=found_skills,
        missing_skills=missing_skills,
        roles=roles,
        feedback=feedback
    )


if __name__ == "__main__":
    app.run(debug=True)