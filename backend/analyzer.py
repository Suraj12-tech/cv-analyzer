import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def analyze_cv_with_ai(cv_text, cv_score_data, github_data=None):

    github_section = ""
    if github_data and "error" not in github_data:
        github_section = f"""
GitHub Profile:
- Username: {github_data.get('username')}
- Public Repos: {github_data.get('public_repos')}
- Top Languages: {', '.join(github_data.get('top_languages', []))}
- Followers: {github_data.get('followers')}
"""

    prompt = f"""
You are a senior HR expert and career consultant for IT/CSE roles in India.

Analyze the following profile data and give a detailed professional report.

CV Score Breakdown (already calculated):
- Skills Score: {cv_score_data['breakdown']['skills']['score']}/30
- Experience Score: {cv_score_data['breakdown']['experience']['score']}/25
- Education Score: {cv_score_data['breakdown']['education']['score']}/20
- Projects Score: {cv_score_data['breakdown']['projects']['score']}/15
- Certifications Score: {cv_score_data['breakdown']['certifications']['score']}/10
- Total CV Score: {cv_score_data['total_score']}/100

Skills Found: {', '.join(cv_score_data['skills_found'][:10])}
Missing Key Skills: {', '.join(cv_score_data['missing_skills'][:8])}

{github_section}

CV Content:
{cv_text[:3000]}

Give your response in EXACTLY this format:

PROFILE SUMMARY:
[2-3 line summary of the candidate]

STRENGTHS:
- [Point 1]
- [Point 2]
- [Point 3]

AREAS TO IMPROVE:
- [Point 1]
- [Point 2]
- [Point 3]

KEYWORD SUGGESTIONS FOR ATS:
- [5 important keywords they should add to CV]

ROLE RECOMMENDATIONS:
- [3 specific job roles this person should apply for]

IMPROVEMENT ROADMAP:
1. [Step 1 - most important]
2. [Step 2]
3. [Step 3]

VERDICT:
[Final 2-line verdict]
"""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    except Exception as e:
        return f"AI Analysis Error: {str(e)}"