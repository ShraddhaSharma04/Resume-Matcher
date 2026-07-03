SKILL_DISPLAY = {
    "python": "Python",
    "java": "Java",
    "c": "C",
    "cpp": "C++",
    "sql": "SQL",
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "html": "HTML",
    "css": "CSS",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "react": "React",
    "node js": "Node.js",
    "express": "Express.js",
    "flask": "Flask",
    "django": "Django",
    "fastapi": "FastAPI",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "nlp": "NLP",
    "data analysis": "Data Analysis",
    "data preprocessing": "Data Preprocessing",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scikit learn": "Scikit-learn",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "git": "Git",
    "github": "GitHub",
    "rest api": "REST API",
    "api": "API",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "linux": "Linux",
    "ci cd": "CI/CD",
    "agile": "Agile",
    "scrum": "Scrum",
    "backend": "Backend Development",
    "frontend": "Frontend Development"
}

SKILLS = list(SKILL_DISPLAY.keys())


def extract_keywords(resume_text, jd_text):
    resume_text = resume_text.lower()
    jd_text = jd_text.lower()

    matched_skills = []
    missing_skills = []

    for skill in SKILLS:
        if skill in jd_text:
            if skill in resume_text:
                matched_skills.append(SKILL_DISPLAY[skill])
            else:
                missing_skills.append(SKILL_DISPLAY[skill])

    if matched_skills or missing_skills:
        return {
            "matched_keywords": sorted(list(set(matched_skills))),
            "missing_keywords": sorted(list(set(missing_skills)))
        }

    # Fallback if no predefined skills are found
    resume_words = set(resume_text.split())
    jd_words = set(jd_text.split())

    common_words = {
        "we", "are", "looking", "for", "with", "and", "or", "the", "a", "an",
        "to", "in", "of", "on", "is", "be", "as", "our", "you", "your",
        "need", "required", "candidate", "role", "job", "description",
        "experience", "knowledge", "skills"
    }

    matched_keywords = resume_words.intersection(jd_words) - common_words
    missing_keywords = jd_words.difference(resume_words) - common_words

    return {
        "matched_keywords": sorted(list(matched_keywords))[:20],
        "missing_keywords": sorted(list(missing_keywords))[:20]
    }