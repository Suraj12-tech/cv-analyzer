from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password      = db.Column(db.String(200), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    analyses      = db.relationship('Analysis', backref='user', lazy=True)

class Analysis(db.Model):
    __tablename__ = 'analyses'
    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    cv_score        = db.Column(db.Float)
    github_score    = db.Column(db.Float)
    linkedin_score  = db.Column(db.Float)
    overall_score   = db.Column(db.Float)
    skills_found    = db.Column(db.Text)
    missing_skills  = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    full_report     = db.Column(db.Text)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)