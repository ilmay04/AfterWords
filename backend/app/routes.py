from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, JournalEntry
from app.nlp_engine import analyzer
from datetime import datetime, timedelta
from sqlalchemy import func

# Create blueprints
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
main_bp = Blueprint('main', __name__)
journal_bp = Blueprint('journal', __name__, url_prefix='/journal')
dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')
api_bp = Blueprint('api', __name__, url_prefix='/api')


# ==================== AUTH ROUTES ====================

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required', 'error')
            return redirect(url_for('auth.register'))
        
        if len(username) < 3:
            flash('Username must be at least 3 characters long', 'error')
            return redirect(url_for('auth.register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return redirect(url_for('auth.register'))
        
        if password != password_confirm:
            flash('Passwords do not match', 'error')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists. Please choose a different one.', 'error')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please use a different email or login.', 'error')
            return redirect(url_for('auth.register'))
        
        # Create user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        # Validation
        if not username:
            flash('Username is required', 'error')
            return redirect(url_for('auth.login'))
        
        if not password:
            flash('Password is required', 'error')
            return redirect(url_for('auth.login'))
        
        # Check user exists and password is correct
        user = User.query.filter_by(username=username).first()
        
        if user is None:
            flash('Username does not exist. Please register or try again.', 'error')
            return redirect(url_for('auth.login'))
        
        if not user.check_password(password):
            flash('Incorrect password. Please try again.', 'error')
            return redirect(url_for('auth.login'))
        
        # All checks passed
        login_user(user, remember=request.form.get('remember'))
        flash(f'Welcome back, {user.username}!', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))


# ==================== MAIN ROUTES ====================

@main_bp.route('/')
def index():
    """Landing page - shows for non-authenticated users, redirects authenticated users to dashboard"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('landing.html')


@main_bp.route('/landing')
def landing():
    """Landing page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('landing.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    entries_count = JournalEntry.query.filter_by(user_id=current_user.id).count()
    recent_entries = JournalEntry.query.filter_by(user_id=current_user.id).order_by(
        JournalEntry.created_at.desc()
    ).limit(5).all()
    
    # Calculate journaling streak
    streak = current_user.get_journaling_streak()
    
    return render_template('dashboard.html', 
                         entries_count=entries_count,
                         recent_entries=recent_entries,
                         streak=streak)


# ==================== JOURNAL ROUTES ====================

@journal_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_entry():
    """Create new journal entry"""
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        
        if not title or not content:
            flash('Title and content are required', 'error')
            return redirect(url_for('journal.new_entry'))
        
        # Analyze with NLP
        analysis = analyzer.analyze_full(content)
        triggers = analyzer.detect_triggers(content)
        
        # Create entry
        entry = JournalEntry(
            user_id=current_user.id,
            title=title,
            content=content,
            sentiment_score=analysis['sentiment']['score'],
            sentiment_label=analysis['sentiment']['label'],
            emotion_label=analysis['emotion']['emotion'],
            risk_level=analysis['risk_level'],
            word_count=analysis['word_count'],
            triggers_detected=triggers['triggers'],
            trigger_severity=triggers['overall_severity']
        )
        
        db.session.add(entry)
        db.session.commit()
        
        # Show trigger awareness message if triggers detected
        if triggers['detected']:
            flash(f"⚠️ We detected some sensitive topics in your entry. Remember to take care of yourself.", 'info')
        
        flash('Journal entry created successfully!', 'success')
        return redirect(url_for('journal.view_entry', entry_id=entry.id))
    
    return render_template('journal/new_entry.html')


@journal_bp.route('/focus', methods=['GET', 'POST'])
@login_required
def focus_writing():
    """Focus writing mode - distraction-free journaling"""
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        
        if not title or not content:
            flash('Title and content are required', 'error')
            return redirect(url_for('journal.focus_writing'))
        
        # Analyze with NLP
        analysis = analyzer.analyze_full(content)
        triggers = analyzer.detect_triggers(content)
        
        # Get AI response
        ai_response = analyzer.get_ai_response(content, analysis)
        
        # Create entry
        entry = JournalEntry(
            user_id=current_user.id,
            title=title,
            content=content,
            sentiment_score=analysis['sentiment']['score'],
            sentiment_label=analysis['sentiment']['label'],
            emotion_label=analysis['emotion']['emotion'],
            risk_level=analysis['risk_level'],
            word_count=analysis['word_count'],
            triggers_detected=triggers['triggers'],
            trigger_severity=triggers['overall_severity']
        )
        
        db.session.add(entry)
        db.session.commit()
        
        # Show trigger awareness message if triggers detected
        if triggers['detected']:
            flash(f"⚠️ We detected some sensitive topics in your entry. Remember to take care of yourself.", 'info')
        
        flash('Journal entry created successfully!', 'success')
        return redirect(url_for('journal.view_entry', entry_id=entry.id))
    
    return render_template('journal/focus_writing.html')


@journal_bp.route('/<int:entry_id>')
@login_required
def view_entry(entry_id):
    """View journal entry"""
    entry = JournalEntry.query.get_or_404(entry_id)
    
    if entry.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('main.dashboard'))
    
    # Get self-care suggestions based on emotion AND risk level
    suggestions = analyzer.get_self_care_suggestions(entry.emotion_label, entry.risk_level)
    
    # Get full analysis for comprehensive view
    full_analysis = analyzer.analyze_full(entry.content)
    recommendations = analyzer.get_risk_based_recommendations(full_analysis)
    
    return render_template('journal/view_entry.html', 
                         entry=entry, 
                         suggestions=suggestions,
                         recommendations=recommendations)


@journal_bp.route('/<int:entry_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_entry(entry_id):
    """Edit journal entry"""
    entry = JournalEntry.query.get_or_404(entry_id)
    
    if entry.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        entry.title = request.form.get('title')
        entry.content = request.form.get('content')
        entry.updated_at = datetime.utcnow()
        
        # Re-analyze
        analysis = analyzer.analyze_full(entry.content)
        triggers = analyzer.detect_triggers(entry.content)
        
        entry.sentiment_score = analysis['sentiment']['score']
        entry.sentiment_label = analysis['sentiment']['label']
        entry.emotion_label = analysis['emotion']['emotion']
        entry.risk_level = analysis['risk_level']
        entry.word_count = analysis['word_count']
        entry.triggers_detected = triggers['triggers']
        entry.trigger_severity = triggers['overall_severity']
        
        db.session.commit()
        
        if triggers['detected']:
            flash(f"⚠️ We detected some sensitive topics in your entry. Remember to take care of yourself.", 'info')
        
        flash('Entry updated successfully!', 'success')
        return redirect(url_for('journal.view_entry', entry_id=entry.id))
    
    return render_template('journal/edit_entry.html', entry=entry)


@journal_bp.route('/<int:entry_id>/delete', methods=['POST'])
@login_required
def delete_entry(entry_id):
    """Delete journal entry"""
    entry = JournalEntry.query.get_or_404(entry_id)
    
    if entry.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('main.dashboard'))
    
    db.session.delete(entry)
    db.session.commit()
    flash('Entry deleted successfully!', 'success')
    return redirect(url_for('main.dashboard'))


@journal_bp.route('/list')
@login_required
def list_entries():
    """List all journal entries"""
    page = request.args.get('page', 1, type=int)
    entries = JournalEntry.query.filter_by(user_id=current_user.id).order_by(
        JournalEntry.created_at.desc()
    ).paginate(page=page, per_page=10)
    
    return render_template('journal/list_entries.html', entries=entries)


# ==================== DASHBOARD/ANALYTICS ROUTES ====================

@dashboard_bp.route('/analytics')
@login_required
def analytics():
    """Analytics dashboard"""
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()
    
    # Calculate statistics
    total_entries = len(entries)
    avg_sentiment = sum(e.sentiment_score for e in entries) / total_entries if entries else 0
    
    # Risk level distribution
    risk_distribution = {
        'Critical Risk': len([e for e in entries if e.risk_level == 'Critical Risk']),
        'High Risk': len([e for e in entries if e.risk_level == 'High Risk']),
        'Medium Risk': len([e for e in entries if e.risk_level == 'Medium Risk']),
        'Low Risk': len([e for e in entries if e.risk_level == 'Low Risk']),
    }
    
    # Emotion distribution
    emotion_distribution = {}
    for entry in entries:
        emotion = entry.emotion_label
        emotion_distribution[emotion] = emotion_distribution.get(emotion, 0) + 1
    
    # Last 7 days trend
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_entries = [e for e in entries if e.created_at >= seven_days_ago]
    
    # Calculate emotional recovery rate
    recovery_data = analyzer.calculate_emotional_recovery_rate(entries)
    
    # Calculate weekly summary
    weekly_data = analyzer.calculate_weekly_summary(entries)
    
    return render_template('dashboard/analytics.html',
                         total_entries=total_entries,
                         avg_sentiment=avg_sentiment,
                         risk_distribution=risk_distribution,
                         emotion_distribution=emotion_distribution,
                         recent_entries=recent_entries,
                         recovery_data=recovery_data,
                         weekly_data=weekly_data)


# ==================== API ROUTES ====================

@api_bp.route('/sentiment-trend')
@login_required
def api_sentiment_trend():
    """Get sentiment trend data for chart"""
    days = request.args.get('days', 30, type=int)
    start_date = datetime.utcnow() - timedelta(days=days)
    
    entries = JournalEntry.query.filter(
        JournalEntry.user_id == current_user.id,
        JournalEntry.created_at >= start_date
    ).order_by(JournalEntry.created_at).all()
    
    data = {
        'dates': [e.created_at.strftime('%Y-%m-%d') for e in entries],
        'sentiments': [e.sentiment_score for e in entries],
        'risk_levels': [e.risk_level for e in entries]
    }
    
    return jsonify(data)


@api_bp.route('/emotion-distribution')
@login_required
def api_emotion_distribution():
    """Get emotion distribution data"""
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()
    
    emotion_dist = {}
    for entry in entries:
        emotion = entry.emotion_label
        emotion_dist[emotion] = emotion_dist.get(emotion, 0) + 1
    
    return jsonify(emotion_dist)


@api_bp.route('/risk-distribution')
@login_required
def api_risk_distribution():
    """Get risk level distribution"""
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()
    
    risk_dist = {
        'Critical Risk': 0,
        'High Risk': 0,
        'Medium Risk': 0,
        'Low Risk': 0
    }
    
    for entry in entries:
        if entry.risk_level in risk_dist:
            risk_dist[entry.risk_level] += 1
    
    return jsonify(risk_dist)


@api_bp.route('/emotional-recovery-rate')
@login_required
def api_recovery_rate():
    """Get emotional recovery rate data"""
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()
    recovery_data = analyzer.calculate_emotional_recovery_rate(entries)
    return jsonify(recovery_data)


@api_bp.route('/weekly-summary')
@login_required
def api_weekly_summary():
    """Get weekly emotional summary"""
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()
    weekly_data = analyzer.calculate_weekly_summary(entries)
    return jsonify(weekly_data)


@api_bp.route('/detect-triggers', methods=['POST'])
@login_required
def api_detect_triggers():
    """Detect trigger words in text"""
    text = request.form.get('text', '')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    triggers = analyzer.detect_triggers(text)
    support_resources = analyzer.get_trigger_support_resources(triggers['categories'])
    
    return jsonify({
        'triggers': triggers,
        'support_resources': support_resources
    })


@api_bp.route('/trigger-statistics')
@login_required
def api_trigger_statistics():
    """Get statistics on detected triggers across all entries"""
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()
    
    # Count trigger categories
    trigger_category_counts = {}
    entries_with_triggers = 0
    
    for entry in entries:
        if entry.triggers_detected:
            entries_with_triggers += 1
            for category in entry.triggers_detected.keys():
                trigger_category_counts[category] = trigger_category_counts.get(category, 0) + 1
    
    # Count by severity
    severity_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    for entry in entries:
        severity = entry.trigger_severity
        if severity in severity_counts:
            severity_counts[severity] += 1
    
    return jsonify({
        'total_entries_with_triggers': entries_with_triggers,
        'trigger_categories': trigger_category_counts,
        'severity_distribution': severity_counts
    })


@api_bp.route('/ai-response', methods=['POST'])
@login_required
def api_ai_response():
    """Generate AI response for journal entry"""
    text = request.form.get('text', '')
    
    if not text or len(text) < 10:
        return jsonify({'error': 'Text too short for analysis'}), 400
    
    # Perform full analysis
    analysis = analyzer.analyze_full(text)
    
    # Get AI response
    ai_response = analyzer.get_ai_response(text, analysis)
    
    return jsonify({
        'response': ai_response,
        'emotion': analysis['emotion']['emotion'],
        'sentiment': analysis['sentiment']['score'],
        'risk_level': analysis['risk_level']
    })


@api_bp.route('/analyze', methods=['POST'])
@login_required
def api_analyze():
    """Real-time text analysis"""
    text = request.form.get('text', '')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    analysis = analyzer.analyze_full(text)
    
    return jsonify({
        'sentiment': analysis['sentiment'],
        'emotion': analysis['emotion'],
        'risk_level': analysis['risk_level'],
        'distress': analysis['distress']
    })

