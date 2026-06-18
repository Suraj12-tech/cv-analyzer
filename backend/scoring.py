import re


IT_SKILLS = [
    "python", "java", "javascript", "c++", "c#", "sql", "html", "css",
    "react", "node", "django", "flask", "spring", "git", "github",
    "docker", "kubernetes", "aws", "azure", "gcp", "linux", "mongodb",
    "postgresql", "mysql", "machine learning", "deep learning", "nlp",
    "tensorflow", "pytorch", "pandas", "numpy", "rest api", "graphql",
    "typescript", "php", "ruby", "swift", "kotlin", "flutter", "android",
    "data analysis", "power bi", "tableau", "excel", "agile", "scrum"
]

CERT_KEYWORDS = [
    "certified", "certification", "aws certified", "google certified",
    "microsoft certified", "oracle certified", "coursera", "udemy",
    "nptel", "hackerrank", "leetcode", "codechef"
]

EDU_KEYWORDS = [
    "b.tech", "b.e", "bca", "mca", "m.tech", "bachelor", "master",
    "phd", "engineering", "computer science", "information technology"
]


def score_cv(cv_text):
    text_lower = cv_text.lower()
    scores = {}

    
    found_skills = [s for s in IT_SKILLS if s in text_lower]
    skill_score  = min(30, len(found_skills) * 2)
    scores["skills"] = {"score": skill_score, "max": 30, "found": found_skills}

  
    exp_score = 0
    if any(w in text_lower for w in ["experience", "worked at", "internship", "job"]):
        exp_score += 10
    years = re.findall(r'(\d+)\s*(?:year|yr)', text_lower)
    if years:
        exp_score += min(15, int(years[0]) * 5)
    scores["experience"] = {"score": min(25, exp_score), "max": 25}

  
    edu_score = 0
    for kw in EDU_KEYWORDS:
        if kw in text_lower:
            edu_score += 5
            break
    cgpa = re.findall(r'(\d+\.\d+)\s*(?:cgpa|gpa)', text_lower)
    if cgpa:
        gpa_val   = float(cgpa[0])
        edu_score += min(15, int((gpa_val / 10) * 15))
    scores["education"] = {"score": min(20, edu_score), "max": 20}

  
    proj_score = 0
    if "project" in text_lower:
        proj_count = text_lower.count("project")
        proj_score = min(15, proj_count * 3)
    scores["projects"] = {"score": proj_score, "max": 15}

    
    cert_score = 0
    for kw in CERT_KEYWORDS:
        if kw in text_lower:
            cert_score += 5
            if cert_score >= 10:
                break
    scores["certifications"] = {"score": cert_score, "max": 10}

    total = sum(v["score"] for v in scores.values())

    missing = [s for s in IT_SKILLS if s not in text_lower][:10]

    return {
        "total_score":    round(total, 1),
        "breakdown":      scores,
        "skills_found":   found_skills,
        "missing_skills": missing
    }


def score_github(github_data):
    if "error" in github_data:
        return {"total_score": 0, "error": github_data["error"]}

    score = 0

    repos = github_data.get("public_repos", 0)
    score += min(40, repos * 4)

    followers = github_data.get("followers", 0)
    score += min(20, followers * 2)

    langs = len(github_data.get("top_languages", []))
    score += min(20, langs * 4)

    top_repos = github_data.get("top_repos", [])
    stars = sum(r.get("stars", 0) for r in top_repos)
    score += min(20, stars * 2)

    return {
        "total_score":  min(100, score),
        "repos":        repos,
        "followers":    followers,
        "languages":    github_data.get("top_languages", []),
        "top_repos":    top_repos
    }



def calculate_overall_score(cv_score, github_score, linkedin_score=50):
    overall = (cv_score * 0.60) + (github_score * 0.30) + (linkedin_score * 0.10)
    return round(overall, 1)