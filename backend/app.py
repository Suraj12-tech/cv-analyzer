import pymysql
pymysql.install_as_MySQLdb()

from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import os, sys, json

load_dotenv()
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model         import db, User, Analysis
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

# MySQL Connection
DB_USER = os.getenv('DB_USER', 'root')
DB_PASS = os.getenv('DB_PASSWORD', '')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '3306')
DB_NAME = os.getenv('DB_NAME', 'cv_analyzer')

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(
    os.path.dirname(__file__), '..', 'uploads'
)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
bcrypt    = Bcrypt(app)
login_mgr = LoginManager(app)
login_mgr.login_view = 'login'

@login_mgr.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()
    print("✅ MySQL Tables ready!")


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data     = request.get_json()
        name     = data.get('name', '').strip()
        email    = data.get('email', '').strip()
        password = data.get('password', '')

        if not name or not email or not password:
            return jsonify({'error': 'Sab fields bharo'}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered hai'}), 400

        hashed = bcrypt.generate_password_hash(password).decode('utf-8')
        user   = User(name=name, email=email, password=hashed)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return jsonify({'success': True, 'name': user.name})

    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data     = request.get_json()
        email    = data.get('email', '').strip()
        password = data.get('password', '')
        user     = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return jsonify({'success': True, 'name': user.name})

        return jsonify({'error': 'Email ya password galat hai'}), 401

    return render_template('index.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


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

    if current_user.is_authenticated:
        try:
            analysis = Analysis(
                user_id         = current_user.id,
                cv_score        = cv_score_data["total_score"],
                github_score    = github_score_data["total_score"],
                overall_score   = overall_score,
                skills_found    = json.dumps(cv_score_data.get("skills_found", [])),
                missing_skills  = json.dumps(cv_score_data.get("missing_skills", [])),
                recommendations = json.dumps(recs),
                full_report     = ai_report
            )
            db.session.add(analysis)
            db.session.commit()
            print(f"✅ Analysis saved to MySQL for user: {current_user.email}")
        except Exception as e:
            print(f"❌ DB save error: {str(e)}")
            db.session.rollback()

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


@app.route('/history')
@login_required
def history():
    try:
        analyses = Analysis.query\
            .filter_by(user_id=current_user.id)\
            .order_by(Analysis.created_at.desc())\
            .limit(10).all()

        result = []
        for a in analyses:
            result.append({
                'date':          a.created_at.strftime('%d %b %Y'),
                'cv_score':      a.cv_score,
                'github_score':  a.github_score,
                'overall_score': a.overall_score,
                'full_report':   a.full_report
            })
        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)