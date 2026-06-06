# AfterWords Project Structure

## 📁 Frontend & Backend Organization

The project is now organized with complete separation between frontend and backend:

```
afterwords/
├── 📂 backend/
│   ├── 📂 app/                      (Flask Application Logic)
│   │   ├── __init__.py             (App factory & initialization)
│   │   ├── models.py               (User & JournalEntry database models)
│   │   ├── routes.py               (All API endpoints & blueprints)
│   │   ├── nlp_engine.py           (NLP emotion analysis engine)
│   │   └── __pycache__/            (Python cache - auto-generated)
│   ├── 📂 instance/                (Database storage)
│   │   └── afterwords.db           (SQLite database)
│   ├── config.py                   (Flask configuration & settings)
│   ├── run.py                      (Backend entry point)
│   └── requirements.txt            (Python dependencies)
│
├── 📂 frontend/
│   ├── 📂 templates/               (HTML Templates)
│   │   ├── base.html              (Base template with layout)
│   │   ├── landing.html           (Landing page)
│   │   ├── dashboard.html         (Main dashboard)
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── journal/
│   │   │   ├── new_entry.html
│   │   │   ├── view_entry.html
│   │   │   ├── edit_entry.html
│   │   │   ├── list_entries.html
│   │   │   └── focus_writing.html
│   │   └── dashboard/
│   │       └── analytics.html
│   └── 📂 static/                 (CSS & JavaScript)
│       ├── css/
│       │   ├── landing.css
│       │   └── style.css
│       └── js/
│           ├── landing.js
│           └── main.js
│
├── 📂 venv/                        (Python virtual environment)
├── 📄 run.py                       (Project entry point - runs backend)
├── 📄 README.md                    (Project documentation)
├── 📄 .gitignore                   (Git configuration)
└── 📄 CLEANUP_SUMMARY.md           (Cleanup history)
```

## 🚀 Running the Application

### From Project Root
```bash
python run.py
```
This runs the backend server on `http://localhost:5000`

### From Backend Directory
```bash
cd backend
python run.py
```

## 📝 File Organization Explanation

### Backend (`/backend`)
Contains all server-side code:
- **app/** - Flask application with routes and business logic
- **config.py** - Configuration settings for different environments
- **run.py** - Server startup script
- **requirements.txt** - Python dependencies
- **instance/** - Database and instance-specific files

### Frontend (`/frontend`)
Contains all client-side code:
- **templates/** - Jinja2 HTML templates for rendering pages
- **static/css/** - Cascading style sheets for styling
- **static/js/** - JavaScript for interactivity and AJAX calls

## 🏗️ Architecture Benefits

✅ **Clear Separation** - Frontend and backend are clearly separated  
✅ **Scalability** - Easy to grow each layer independently  
✅ **Maintainability** - Developers can work on frontend/backend separately  
✅ **Deployment Flexibility** - Could deploy frontend and backend separately  
✅ **Code Organization** - Related files are grouped together  

## 📦 Dependencies

### Backend Requirements (see `/backend/requirements.txt`)
- Flask - Web framework
- SQLAlchemy - Database ORM
- Flask-Login - User authentication
- TextBlob - Sentiment analysis
- NLTK - Natural Language Toolkit

### Frontend
- HTML5 for structure
- CSS3 for styling
- Vanilla JavaScript for interactivity
- Chart.js for data visualization

## 🔧 Development Workflow

1. **Backend Development**
   - Edit files in `/backend/app/`
   - Modify routes in `/backend/app/routes.py`
   - Update models in `/backend/app/models.py`
   - Server auto-reloads on changes (debug mode)

2. **Frontend Development**
   - Edit templates in `/frontend/templates/`
   - Edit styles in `/frontend/static/css/`
   - Edit JavaScript in `/frontend/static/js/`
   - Changes visible on page refresh

3. **Testing**
   - Run `python run.py` from project root
   - Access at `http://localhost:5000`

## 📂 Adding New Features

### New Backend Route
1. Add route function in `/backend/app/routes.py`
2. Register blueprint in `/backend/app/__init__.py`
3. Define database model in `/backend/app/models.py` if needed

### New Frontend Page
1. Create template in `/frontend/templates/`
2. Add CSS in `/frontend/static/css/` if needed
3. Add JavaScript in `/frontend/static/js/` if needed
4. Link from existing templates

## ⚙️ Configuration

Server settings are in `/backend/config.py`:
- Database location
- Flask settings
- Environment-specific configurations
- NLP settings

## 📚 Project Type
**Full-Stack Flask Web Application** for mental health emotional wellness monitoring with NLP-powered journal analysis.
