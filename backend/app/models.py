from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    journal_entries = db.relationship('JournalEntry', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_journaling_streak(self):
        try:
            # Get all entries ordered by date (most recent first)
            entries = JournalEntry.query.filter_by(user_id=self.id).order_by(
                JournalEntry.created_at.desc()
            ).all()
            
            if not entries:
                return 0
            
            # Get unique dates
            entry_dates = sorted(
                set(entry.created_at.date() for entry in entries),
                reverse=True
            )
            
            if not entry_dates:
                return 0
            
            # Check if there's an entry today or yesterday to start counting
            today = datetime.utcnow().date()
            first_entry_date = entry_dates[0]
            
            # If no entry today or yesterday, streak is broken
            if (today - first_entry_date).days > 1:
                return 0
            
            # Count consecutive days
            streak = 0
            for entry_date in entry_dates:
                expected_date = first_entry_date - timedelta(days=streak)
                if entry_date == expected_date:
                    streak += 1
                else:
                    break
            
            return streak
        except Exception as e:
            # If anything goes wrong, return 0
            return 0
    
    def __repr__(self):
        return f'<User {self.username}>'


class JournalEntry(db.Model):
    __tablename__ = 'journal_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Emotion analysis fields
    sentiment_score = db.Column(db.Float, default=0.0)
    sentiment_label = db.Column(db.String(50), default='neutral')
    emotion_label = db.Column(db.String(50), default='neutral')
    risk_level = db.Column(db.String(50), default='Low Risk')
    word_count = db.Column(db.Integer, default=0)
    
    # Trigger detection fields
    triggers_detected = db.Column(db.JSON, default={})
    trigger_severity = db.Column(db.String(20), default='low')
    
    def __repr__(self):
        return f'<JournalEntry {self.id} - {self.title}>'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
