# SMARRTIF AI services recommend karta hai based on skill gaps

SMARRTIF_COURSES = {
    "python":          {"name": "Python Mastery Course",        "url": "https://smarrtifai.com"},
    "machine learning":{"name": "ML & AI Bootcamp",             "url": "https://smarrtifai.com"},
    "deep learning":   {"name": "Deep Learning with PyTorch",   "url": "https://smarrtifai.com"},
    "sql":             {"name": "SQL & Database Design",         "url": "https://smarrtifai.com"},
    "aws":             {"name": "AWS Cloud Practitioner",        "url": "https://smarrtifai.com"},
    "docker":          {"name": "Docker & DevOps Basics",        "url": "https://smarrtifai.com"},
    "react":           {"name": "React.js Frontend Dev",         "url": "https://smarrtifai.com"},
    "data analysis":   {"name": "Data Analysis with Pandas",     "url": "https://smarrtifai.com"},
    "power bi":        {"name": "Power BI for Analysts",         "url": "https://smarrtifai.com"},
    "nlp":             {"name": "NLP & Text Analytics",          "url": "https://smarrtifai.com"},
}

LEVEL_RECOMMENDATIONS = {
    "low":    ["Python Mastery Course", "SQL & Database Design", "Git & GitHub Basics"],
    "medium": ["AWS Cloud Practitioner", "Docker & DevOps Basics", "Data Analysis with Pandas"],
    "high":   ["ML & AI Bootcamp", "Deep Learning with PyTorch", "System Design & Architecture"],
}

def get_recommendations(missing_skills, overall_score):
    recommendations = []

  
    for skill in missing_skills:
        skill_lower = skill.lower()
        if skill_lower in SMARRTIF_COURSES:
            recommendations.append(SMARRTIF_COURSES[skill_lower])

    if overall_score < 40:
        level = "low"
    elif overall_score < 70:
        level = "medium"
    else:
        level = "high"

    level_recs = LEVEL_RECOMMENDATIONS[level]

    return {
        "skill_based":   recommendations[:5],
        "level":         level,
        "level_based":   level_recs,
        "message":       get_message(overall_score)
    }

def get_message(score):
    if score < 40:
        return "Abhi foundation strong karo — basic skills pe focus karo!"
    elif score < 60:
        return "Achha start hai! Kuch key skills add karo aur projects banao."
    elif score < 80:
        return "Bahut achha! Advanced skills aur certifications se aur upar jao."
    else:
        return "Excellent profile! Leadership aur open source contributions pe dhyan do."