# AfterWords - AI-Based Emotional Pattern & Silent Distress Detection System

## 📋 Project Overview

AfterWords is a full-stack web application designed to detect unexpressed emotions and silent emotional distress by analyzing user-written journal entries. The system uses Natural Language Processing (NLP) to identify emotional patterns and provide early awareness of emotional decline.

### Key Features
- ✍️ **Journal Entry Creation** - Users write daily reflections
- 🧠 **AI Emotion Detection** - NLP-based sentiment and emotion analysis
- 📊 **Emotional Trend Tracking** - Visualize patterns over time
- ⚠️ **Risk Level Assessment** - Identify potential emotional distress
- 📈 **Comprehensive Analytics** - Dashboard with charts and statistics
- 🔒 **Privacy-Focused** - Secure user authentication and data storage

## 🛠️ Technology Stack

### Frontend
- **HTML/CSS** - Semantic markup with Tailwind CSS
- **JavaScript** - Interactive features and real-time analysis
- **Chart.js** - Data visualization

### Backend
- **Python** - Core programming language
- **Flask** - Web framework
- **SQLAlchemy** - ORM for database
- **Flask-Login** - User authentication

### AI/ML
- **TextBlob** - Sentiment analysis
- **NLTK** - Natural Language Toolkit for text processing

### Database
- **SQLite** - Lightweight, file-based database

## 📁 Project Structure

AfterWords uses a clean **Frontend/Backend separation** for better maintainability and scalability:

```
afterwords/
├── backend/                     # Server-side application
│   ├── app/
│   │   ├── __init__.py         # Flask app factory
│   │   ├── models.py           # Database models
│   │   ├── routes.py           # API routes and handlers
│   │   └── nlp_engine.py       # NLP analysis engine
│   ├── config.py               # Configuration settings
│   ├── run.py                  # Backend entry point
│   ├── requirements.txt        # Python dependencies
│   └── instance/               # Database storage
│
├── frontend/                    # Client-side interface
│   ├── templates/              # HTML pages
│   │   ├── auth/              # Login, registration pages
│   │   ├── journal/           # Journal entry pages
│   │   ├── dashboard/         # Analytics pages
│   │   └── base.html          # Base template
│   └── static/
│       ├── css/               # Styles
│       └── js/                # JavaScript
│
├── run.py                      # Project entry point
├── README.md                   # This file
└── PROJECT_STRUCTURE.md        # Detailed structure guide

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Navigate to the project directory**
   ```bash
   cd afterwords
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   - **From project root:**
     ```bash
     pip install -r requirements.txt
     ```
   - **OR from backend directory:**
     ```bash
     pip install -r backend/requirements.txt
     ```

4. **Run the application**
   - **From project root:**
     ```bash
     python run.py
     ```
   - **OR from backend directory:**
     ```bash
     cd backend
     python run.py
     ```
   The application will start at `http://localhost:5000`

5. **Access the application**
   - Open your browser and navigate to `http://localhost:5000`
   - Register a new account
   - Start creating journal entries!

## 📚 How It Works

### 1. User Registration & Authentication
- Users create accounts with username, email, and password
- Passwords are securely hashed using Werkzeug

### 2. Journal Entry Creation
- Users write journal entries describing their thoughts and feelings
- Entries are stored with timestamps

### 3. NLP Analysis
The NLP engine performs multiple analyses:

**Sentiment Analysis**
- Uses TextBlob to calculate sentiment polarity (-1 to 1)
- Classifies as: very_negative, negative, neutral, positive, very_positive

**Emotion Detection**
- Scans text for emotion keywords (happy, sad, angry, anxious, etc.)
- Identifies dominant emotion with confidence score

**Distress Detection**
- Identifies keywords indicating emotional distress
- Detects critical warning signs

**Risk Assessment**
- Combines all analyses to assign risk level:
  - 🟢 **Low Risk** - Good emotional health
  - 🟡 **Medium Risk** - Maintain awareness
  - 🟠 **High Risk** - Monitor wellbeing
  - 🔴 **Critical Risk** - Consider professional support

### 4. Dashboard & Analytics
- Real-time sentiment trends (line chart)
- Emotion distribution (bar chart)
- Risk level breakdown
- Comprehensive statistics

## 🔐 Privacy & Ethics

**Important Notes:**
- ⚠️ This system is **NOT** a medical diagnosis tool
- 📋 All data is stored securely and never shared
- 👤 User privacy is paramount
- 🆘 Users are encouraged to seek professional help when needed

## 🎯 Features Breakdown

### Dashboard
- Overview of total entries and emotional status
- Quick access to write new entries
- Recent entries at a glance
- Link to detailed analytics

### Journal Entries
- **Create** - Write new entries with automatic analysis
- **View** - See detailed emotional analysis
- **Edit** - Update entries and re-analyze
- **Delete** - Remove entries
- **List** - View all entries with pagination

### Analytics
- **Sentiment Trend** - Line chart showing sentiment over time
- **Risk Distribution** - Pie chart of risk levels
- **Emotion Distribution** - Bar chart of detected emotions
- **Key Statistics** - Total entries, average sentiment, etc.

## 🧠 NLP Engine Details

### Emotion Keywords (Mapped)
- **Happy**: joy, joyful, delighted, excited, cheerful, etc.
- **Sad**: depressed, unhappy, miserable, heartbroken, lonely, etc.
- **Angry**: furious, rage, annoyed, irritated, frustrated, etc.
- **Anxious**: worried, nervous, stressed, scared, fearful, etc.
- **Calm**: peaceful, relaxed, serene, tranquil, composed, etc.
- **Confused**: bewildered, puzzled, uncertain, lost, etc.
- **Disgusted**: repulsed, gross, sick, nasty, etc.

### Distress Keywords
- Crisis indicators: suicide, kill, hurt, hopeless, worthless, etc.
- Isolation indicators: alone, isolated, empty, numb, etc.
- Severity indicators: terrible, worst, giving up, no point, etc.

## ⚙️ Configuration

Edit `config.py` to customize:
- Database URI
- Secret key for sessions
- Emotion detection thresholds
- Risk level mappings

## 🧪 Testing the Application

1. **Create an account** - Register with a test username
2. **Write entries** - Create multiple journal entries with different tones
3. **View analytics** - Check dashboard to see patterns
4. **Test functionality** - Edit, delete, and view entries

### Sample Test Entries:
- Positive: "Today was amazing! I'm so happy and excited about the future."
- Negative: "I'm feeling really down and hopeless. Nothing seems to work out."
- Mixed: "I had a great day at work, but feeling anxious about the upcoming deadline."

## 📊 Database Schema

### Users Table
```sql
users:
  - id (Primary Key)
  - username (Unique)
  - email (Unique)
  - password_hash
  - created_at
  - updated_at
```

### Journal Entries Table
```sql
journal_entries:
  - id (Primary Key)
  - user_id (Foreign Key)
  - title
  - content
  - sentiment_score (-1 to 1)
  - sentiment_label
  - emotion_label
  - risk_level
  - word_count
  - created_at
  - updated_at
```

## 🚀 Deployment

### Production Checklist
- [ ] Set `DEBUG = False` in production
- [ ] Use strong `SECRET_KEY`
- [ ] Set up environment variables
- [ ] Use production database (PostgreSQL recommended)
- [ ] Enable HTTPS
- [ ] Set up logging and monitoring
- [ ] Configure CORS if needed

### Deployment Options
- Heroku
- AWS (EC2, Elasticbeanstalk)
- Google Cloud Platform
- DigitalOcean
- Azure App Service

## 🐛 Troubleshooting

### Virtual Environment Issues
```bash
# If venv activation fails
python -m venv venv --clear
```

### Database Issues
```bash
# Reset database
rm instance/afterwords.db
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

### Port Already in Use
```bash
# Change port in run.py
app.run(debug=True, host='0.0.0.0', port=5001)
```

## 📖 API Endpoints

### Authentication
- `GET/POST /auth/register` - User registration
- `GET/POST /auth/login` - User login
- `GET /auth/logout` - User logout

### Journal
- `GET/POST /journal/new` - Create entry
- `GET /journal/<id>` - View entry
- `GET/POST /journal/<id>/edit` - Edit entry
- `POST /journal/<id>/delete` - Delete entry
- `GET /journal/list` - List entries

### Dashboard
- `GET /dashboard` - Main dashboard
- `GET /dashboard/analytics` - Analytics page

### API
- `GET /api/sentiment-trend` - Sentiment data
- `GET /api/emotion-distribution` - Emotion data
- `GET /api/risk-distribution` - Risk data
- `POST /api/analyze` - Real-time analysis

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Enhanced NLP models (using spaCy, transformers)
- Mobile app version
- Deep learning emotion detection
- Integration with health wearables
- Multi-language support
- Community features

## 📝 License

This project is open source and available under the MIT License.

## ⚖️ Disclaimer

**IMPORTANT:** AfterWords is an emotional awareness tool designed for personal reflection and pattern recognition. It is **NOT** a substitute for professional mental health treatment or medical advice. If you or someone you know is struggling with mental health:

- **In the US:** National Suicide Prevention Lifeline: 1-800-273-8255
- **In the UK:** Samaritans: 116 123
- **International:** findahelpline.com

Always consult with qualified mental health professionals for diagnosis and treatment.

## 🙏 Acknowledgments

- Built with Flask and Tailwind CSS
- NLP powered by TextBlob and NLTK
- Charts by Chart.js

---

**Created:** February 2026
**Version:** 1.0.0
**Status:** Active Development

For questions or support, please create an issue in the project repository.
