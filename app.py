from flask import Flask, render_template, request
import PyPDF2
import os

app = Flask(__name__)

# --- Skills database ---
SKILLS = [
    "python", "java", "c++", "sql", "html", "css", "javascript",
    "react", "node", "flask", "django",
    "machine learning", "deep learning", "ai",
    "data analysis", "pandas", "numpy",
    "git", "github", "linux"
]

# --- Extract text from resume PDF ---
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text.lower()

# --- Extract skills from text ---
def extract_skills(text):
    found = []
    for skill in SKILLS:
        if skill in text:
            found.append(skill)
    return list(set(found))

# --- Detect if job description is actually a resume ---
def is_probably_resume(text):
    keywords = ["education", "experience", "projects", "skills"]
    count = 0
    for word in keywords:
        if word in text.lower():
            count += 1
    return count == len(keywords)

# --- Flask Routes ---
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        resume = request.files["resume"]
        job_desc = request.form["job"]

        resume_text = extract_text_from_pdf(resume)
        job_text = job_desc.lower()

        if is_probably_resume(job_text):
            return "❌ Please paste a JOB DESCRIPTION, not a resume."

        resume_skills = extract_skills(resume_text)
        job_skills = extract_skills(job_text)

        matched = list(set(resume_skills) & set(job_skills))
        missing = list(set(job_skills) - set(resume_skills))

        if len(job_skills) == 0:
            score = 0
        else:
            score = int((len(matched) / len(job_skills)) * 100)

        improvement_tips = [f"Consider adding or improving your knowledge of '{skill}'." for skill in missing]

        return render_template(
            "result.html",
            score=score,
            matched=matched,
            missing=missing,
            improvement_tips=improvement_tips
        )

    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
