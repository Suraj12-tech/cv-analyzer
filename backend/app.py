from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import os, sys, json

load_dotenv()
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_extractor import extract_text_from_pdf
from analyzer      import analyze_cv_with_ai
from scoring       import score_cv, score_github, calculate_overall_score
from recommender   import get_recommendations
from scrapers      import get_github_data, get_linkedin_data


app = Flask(
    __name__,
    template_folder='../frontend/templates',
    static_folder='../frontend/static'
)

app.config['UPLOAD_FOLDER'] = os.path.join(
    os.path.dirname(__file__), '..', 'uploads'
)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

print("✅ App initialized without database!")


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    cv_text       = ""
    github_data   = {}
    linkedin_data = {}


    if 'cv' in request.files and request.files['cv'].filename != '':
        file = request.files['cv']
        if not file.filename.endswith('.pdf'):
            return jsonify({'error': 'Sirf PDF allowed hai'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        cv_text = extract_text_from_pdf(filepath)
        os.remove(filepath)

        if cv_text.startswith("ERROR"):
            return jsonify({'error': cv_text}), 400


    github_username = request.form.get('github_username', '').strip()
    if github_username:
        github_data = get_github_data(github_username)

   
    linkedin_url = request.form.get('linkedin_url', '').strip()
    if linkedin_url:
        linkedin_data = get_linkedin_data(linkedin_url)

    if not cv_text and not github_username:
        return jsonify({'error': 'CV ya GitHub username dono mein se kuch toh do'}), 400


    cv_score_data = score_cv(cv_text) if cv_text else {
        "total_score": 0,
        "breakdown":   {},
        "skills_found": [],
        "missing_skills": []
    }
    github_score_data = score_github(github_data) if github_data else {"total_score": 0}
    overall_score = calculate_overall_score(
        cv_score_data["total_score"],
        github_score_data["total_score"]
    )

    ai_report = analyze_cv_with_ai(
        cv_text, cv_score_data, github_data
    ) if cv_text else "CV upload nahi hua"

    recs = get_recommendations(
        cv_score_data.get("missing_skills", []),
        overall_score
    )

    return jsonify({
        'cv_score':       cv_score_data["total_score"],
        'github_score':   github_score_data["total_score"],
        'overall_score':  overall_score,
        'cv_breakdown':   cv_score_data.get("breakdown", {}),
        'skills_found':   cv_score_data.get("skills_found", []),
        'missing_skills': cv_score_data.get("missing_skills", []),
        'github_data':    github_score_data,
        'recommendations': recs,
        'ai_report':      ai_report
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)