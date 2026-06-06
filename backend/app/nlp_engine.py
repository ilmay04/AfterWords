from textblob import TextBlob
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import re

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class EmotionAnalyzer:

    EMOTION_KEYWORDS = {
        'happy': {
            'keywords': ['happy', 'joy', 'joyful', 'delighted', 'excited', 'cheerful', 'great', 'wonderful', 'amazing', 
                        'fantastic', 'brilliant', 'love', 'blessed', 'grateful', 'thankful', 'proud', 'confident', 'thrilled',
                        'elated', 'euphoric', 'ecstatic', 'blissful', 'energized', 'motivated', 'inspired'],
            'weight': 1.0
        },
        'sad': {
            'keywords': ['sad', 'depressed', 'unhappy', 'miserable', 'heartbroken', 'lonely', 'down', 'gloomy', 
                        'devastated', 'disappointed', 'sorrowful', 'grief', 'tears', 'broke', 'hurt', 'pain', 'crying',
                        'upset', 'devastation', 'loss', 'lost', 'empty', 'exhausted', 'drained', 'hopeless', 'failed', 'worthless',
                        'numb', 'apathetic', 'disconnected', 'withdrawn', 'forlorn', 'dejected'],
            'weight': 1.3
        },
        'angry': {
            'keywords': ['angry', 'furious', 'rage', 'annoyed', 'irritated', 'frustrated', 'mad', 'upset', 
                        'livid', 'hate', 'despise', 'disgusted', 'outraged', 'bitter', 'resentful', 'pissed', 'furious',
                        'enraged', 'seething', 'boiling', 'incensed', 'irate', 'hostile'],
            'weight': 1.2
        },
        'anxious': {
            'keywords': ['anxious', 'worried', 'nervous', 'stressed', 'scared', 'fearful', 'tense', 'panic', 
                        'afraid', 'dread', 'overwhelmed', 'uneasy', 'apprehensive', 'restless', 'concerned', 'terrified',
                        'frightened', 'trembling', 'anxious', 'jittery', 'stressed out', 'pressured', 'on edge'],
            'weight': 1.4
        },
        'stressed': {
            'keywords': ['stressed', 'stress', 'pressure', 'overwhelmed', 'overworked', 'burnt out', 'burnout', 'exhausted',
                        'fatigued', 'tired', 'weary', 'drained', 'depleted', 'tapped out', 'maxed out', 'at my limit',
                        'can\'t handle', 'too much', 'drowning', 'suffocating', 'tight knot'],
            'weight': 1.35
        },
        'burnout': {
            'keywords': ['burnout', 'burnt out', 'burned out', 'emotionally exhausted', 'mentally exhausted', 'worn out',
                        'running on empty', 'hit a wall', 'no energy', 'completely drained', 'numb', 'detached',
                        'cynical', 'ineffective', 'losing motivation', 'can\'t focus', 'brain fog', 'dissociated'],
            'weight': 1.5
        },
        'growth': {
            'keywords': ['growth', 'growing', 'learned', 'realized', 'understand', 'insight', 'breakthrough', 'progress',
                        'improvement', 'moving forward', 'healing', 'recovered', 'stronger', 'resilient', 'overcame',
                        'achieved', 'succeeded', 'proud of myself', 'accomplished', 'milestone'],
            'weight': 1.1
        },
        'neutral': {
            'keywords': [],
            'weight': 0.5
        }
    }
    
    SUBTLE_EMOTIONS = {
        'shame': {
            'keywords': ['ashamed', 'shame', 'embarrassed', 'humiliated', 'mortified', 'looks terrible', 'feel stupid',
                        'idiot', 'failure', 'pathetic', 'worthless', 'can\'t face', 'what\'s wrong with me'],
            'severity': 'high',
            'weight': 1.2
        },
        'guilt': {
            'keywords': ['guilty', 'guilt', 'to blame', 'my fault', 'shouldn\'t have', 'regret', 'sorry', 'forgive me',
                        'can\'t forgive myself', 'let them down', 'failed them', 'betrayed'],
            'severity': 'high',
            'weight': 1.2
        },
        'jealousy': {
            'keywords': ['jealous', 'jealousy', 'envious', 'envy', 'unfair', 'why them', 'not fair', 'resentful'],
            'severity': 'medium',
            'weight': 0.9
        },
        'loneliness': {
            'keywords': ['lonely', 'loneliness', 'alone', 'isolated', 'no one understands', 'friendless', 'left out',
                        'nobody cares', 'excluded', 'separate from', 'disconnected'],
            'severity': 'high',
            'weight': 1.1
        },
        'nostalgia': {
            'keywords': ['miss', 'nostalgia', 'reminiscing', 'remember when', 'wish i could go back', 'simpler times',
                        'fond memories', 'used to', 'back then', 'long for'],
            'severity': 'low',
            'weight': 0.7
        }
    }
    
    BURNOUT_INDICATORS = [
        'burned out', 'burnt out', 'burnout', 'emotionally exhausted', 'mentally exhausted', 'worn out',
        'running on empty', 'hit a wall', 'no energy left', 'completely drained', 'can\'t do this anymore',
        'lost all motivation', 'cynical', 'can\'t focus', 'brain fog', 'dissociated', 'going through motions',
        'nothing matters', 'pointless', 'what\'s the point', 'mechanical', 'robotic', 'just surviving',
        'constant fatigue', 'never rested', 'always tired', 'chronic stress', 'ongoing stress'
    ]
    
    GROWTH_INDICATORS = [
        'realized', 'learned', 'understood', 'insight', 'breakthrough', 'progress', 'improvement',
        'moving forward', 'healing', 'recovered', 'stronger', 'resilient', 'overcame', 'achieved',
        'succeeded', 'proud of', 'accomplished', 'milestone', 'turning point', 'breakthrough', 'changed',
        'transformed', 'grown', 'mature', 'conscious', 'aware', 'self-aware', 'know myself better'
    ]
    
    EMOTIONAL_TRANSITION = {
        'improvement': ['getting better', 'improving', 'feeling stronger', 'more confident', 'hopeful', 
                       'things are looking up', 'turned around', 'starting to feel', 'moving past'],
        'deterioration': ['getting worse', 'declining', 'falling apart', 'unraveling', 'breaking down',
                         'spiraling', 'losing it', 'falling deeper'],
        'stability': ['stable', 'steady', 'consistent', 'same as usual', 'no change', 'maintaining'],
        'cyclical': ['up and down', 'rollercoaster', 'cycles', 'fluctuating', 'one day good', 'other days bad']
    }
    
    CLOSURE_INDICATORS = [
        'accepted', 'acceptance', 'made peace', 'let go', 'moved on', 'closure', 'resolved',
        'past me', 'behind me', 'over it', 'done grieving', 'forgiven', 'forgave myself',
        'finally understand', 'makes sense now', 'it\'s okay', 'i\'m okay with it'
    ]
    
    NUMBNESS_INDICATORS = [
        'numb', 'numbness', 'empty', 'hollow', 'dissociated', 'dissociation', 'disconnected', 'detached',
        'can\'t feel', 'feeling nothing', 'no emotions', 'emotionally flat', 'blank', 'not present',
        'going through motions', 'autopilot', 'in a daze', 'not really here', 'felt nothing',
        'can\'t feel anything', 'shut down', 'iced out', 'dead inside', 'emotionless'
    ]
    
    SELF_WORTH_COLLAPSE_INDICATORS = [
        'worthless', 'worthless piece', 'no value', 'useless', 'pathetic', 'failure', 'loser',
        'don\'t deserve', 'undeserving', 'unlovable', 'unworthy', 'ashamed', 'disgrace',
        'hate myself', 'hate who i am', 'can\'t stand myself', 'disgusting', 'abomination',
        'not good enough', 'never good enough', 'always mess up', 'i am the problem',
        'everyone would be better off without me', 'nobody would miss me', 'i ruin everything'
    ]
    
    BURDEN_BELIEF_INDICATORS = [
        'burden', 'burdened', 'burden on', 'in the way', 'nuisance', 'annoying', 'too much',
        'too needy', 'too demanding', 'taking advantage', 'selfish', 'draining others',
        'people would be better off', 'better without me', 'only get in the way', 'dead weight',
        'bringing everyone down', 'everyone tired of me', 'should leave', 'should disappear'
    ]
    
    CRISIS_ESCALATION_INDICATORS = [
        'getting worse', 'escalating', 'spiraling', 'out of control', 'falling apart', 'can\'t stop it',
        'things are falling apart', 'losing grip', 'everything\'s crashing', 'unraveling', 'breaking down',
        'situation is dire', 'desperate', 'no way out', 'trapped', 'nowhere to turn', 'all hope lost',
        'point of no return', 'too late', 'inevitable', 'unstoppable', 'can\'t be stopped'
    ]
    
    INCREASED_HARM_INDICATORS = [
        'harming myself more', 'cutting deeper', 'more often', 'escalating', 'worse self-harm',
        'pushing farther', 'need more pain', 'want to hurt more', 'can\'t stop hurting myself',
        'the pain helps', 'need the pain', 'addiction to', 'can\'t function without'
    ]
    
    CRITICAL_DISTRESS_KEYWORDS = [
        'suicide', 'kill myself', 'hurt myself', 'end it', 'no point living',
        'want to die', 'don\'t want to exist', 'worthless', 'nobody cares',
        'end my life', 'harm myself', 'take my own life', 'not worth it',
        'better off dead', 'rather be dead', 'kill myself', 'death',
        'hang myself', 'overdose', 'cut myself'
    ]
    
    HIGH_RISK_DISTRESS_KEYWORDS = [
        'help', 'died', 'dead', 'kill', 'hurt', 'pain', 'suffering', 'terrible', 'worst', 
        'hopeless', 'giving up', 'can\'t take', 'done with', 'tired of',
        'empty', 'numb', 'lost', 'broken', 'destroyed', 'failing', 'failure',
        'useless', 'failure', 'pathetic', 'disgusting', 'hate myself',
        'hate my life', 'nothing matters', 'pointless', 'what\'s the point',
        'can\'t go on', 'can\'t do this', 'unbearable', 'can\'t handle'
    ]
    
    INTENSIFIERS = ['very', 'extremely', 'absolutely', 'completely', 'utterly', 'so', 'really']
    
    NEGATORS = ['not', 'no', 'none', 'never', 'neither', 'nobody', 'nothing']
    
    TRIGGER_WORDS = {
        'trauma': {
            'keywords': ['abuse', 'assault', 'attacked', 'traumatic', 'trauma', 'violence', 'violent', 'flashback', 
                        'nightmare', 'triggered', 'trigger', 'ptsd', 'rape', 'molested', 'beaten', 'threat', 'threatened'],
            'severity': 'high',
            'support': 'Consider reaching out to a trauma counselor or support hotline'
        },
        'self_harm': {
            'keywords': ['cut', 'cutting', 'self harm', 'self-harm', 'self injury', 'self-injury', 'hurt myself', 
                        'injure myself', 'blade', 'razor', 'poison', 'pills', 'overdose', 'burn', 'burning myself'],
            'severity': 'critical',
            'support': 'If you are in crisis, please reach out to a mental health professional immediately'
        },
        'eating_disorder': {
            'keywords': ['eating disorder', 'anorexia', 'bulimia', 'binge eating', 'purging', 'fasting', 
                        'starving', 'calorie counting', 'body image', 'diet culture', 'food anxiety', 'restrict eating'],
            'severity': 'high',
            'support': 'Consider seeking support from a medical professional or eating disorder specialist'
        },
        'substance_use': {
            'keywords': ['alcohol', 'drunk', 'drinking', 'drugs', 'high', 'cocaine', 'heroin', 'meth', 'addiction', 
                        'addicted', 'substance abuse', 'smoking', 'cigarettes', 'weed', 'marijuana', 'pills', 'medication'],
            'severity': 'high',
            'support': 'Addiction support resources are available. Consider speaking with a counselor'
        },
        'relationship_crisis': {
            'keywords': ['breakup', 'broke up', 'betrayal', 'cheating', 'cheated', 'betrayed', 'alone', 'rejection', 
                        'rejected', 'abandonment', 'abandoned', 'toxic', 'abusive partner', 'controlling', 'manipulative'],
            'severity': 'medium',
            'support': 'Reach out to friends, family, or a counselor for support through this difficult time'
        },
        'work_academic': {
            'keywords': ['fired', 'laid off', 'jobless', 'unemployment', 'failed exam', 'failing class', 'expelled', 
                        'expulsion', 'homework', 'deadline', 'boss', 'workplace', 'quit job', 'stressed about work'],
            'severity': 'medium',
            'support': 'Academic and career counseling services can provide guidance and support'
        },
        'health_concerns': {
            'keywords': ['diagnosis', 'diagnosed', 'disease', 'cancer', 'illness', 'sick', 'hospital', 'surgery', 
                        'chronic', 'disability', 'pain', 'medical', 'doctor', 'treatment', 'medication side effects'],
            'severity': 'medium',
            'support': 'Speak with your healthcare provider about mental health support during medical challenges'
        },
        'loss_grief': {
            'keywords': ['death', 'died', 'dead', 'funeral', 'loss', 'lost someone', 'passed away', 'grieving', 'bereavement', 
                        'mourning', 'missing you', 'never see you again', 'gone forever'],
            'severity': 'high',
            'support': 'Grief counseling and support groups can help during this difficult time'
        },
        'financial': {
            'keywords': ['debt', 'broke', 'bankruptcy', 'eviction', 'foreclosure', 'homeless', 'can\'t pay rent', 
                        'money problems', 'financial crisis', 'poor', 'struggling financially', 'no money'],
            'severity': 'medium',
            'support': 'Financial counseling services and community resources can provide practical assistance'
        },
        'isolation': {
            'keywords': ['alone', 'lonely', 'isolated', 'no friends', 'nobody likes me', 'friendless', 
                        'excluded', 'left out', 'social anxiety', 'can\'t connect', 'doesn\'t understand me'],
            'severity': 'medium',
            'support': 'Connecting with support communities or a therapist can help reduce feelings of isolation'
        }
    }
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
    
    def analyze_sentiment(self, text):
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        if polarity > 0.5:
            label = 'very_positive'
        elif polarity > 0.1:
            label = 'positive'
        elif polarity < -0.5:
            label = 'very_negative'
        elif polarity < -0.1:
            label = 'negative'
        else:
            label = 'neutral'
        
        return {
            'score': polarity,
            'label': label,
            'subjectivity': blob.sentiment.subjectivity
        }
    
    def _check_negation_before_keyword(self, text_lower, keyword, context_window=5):
        """Check if a keyword is negated within a context window"""
        pattern = r'\b' + re.escape(keyword) + r'\b'
        for match in re.finditer(pattern, text_lower):
            start_pos = match.start()
            # Look back up to context_window words
            context_start = max(0, start_pos - 50)  # ~5-10 words back
            context = text_lower[context_start:start_pos]
            
            # Check for negators in context
            for negator in self.NEGATORS:
                if re.search(r'\b' + negator + r'\b', context):
                    return True
        return False
    
    def detect_emotion(self, text):
        text_lower = text.lower()
        words = text_lower.split()
        
        emotion_scores = {}
        
        for emotion, emotion_data in self.EMOTION_KEYWORDS.items():
            if emotion == 'neutral':
                continue
                
            score = 0
            keyword_matches = 0
            
            for keyword in emotion_data['keywords']:
                pattern = r'\b' + re.escape(keyword) + r'\b'
                total_matches = len(re.findall(pattern, text_lower))
                
                # Check for negation
                if self._check_negation_before_keyword(text_lower, keyword):
                    # Reduce score significantly for negated emotions
                    total_matches = max(0, total_matches - 1)
                
                # Check for intensifiers before keyword
                intensified = 0
                for intensifier in self.INTENSIFIERS:
                    pattern_intensified = r'\b' + intensifier + r'\s+' + re.escape(keyword) + r'\b'
                    intensified += len(re.findall(pattern_intensified, text_lower))
                
                # Don't count intensified if negated
                if self._check_negation_before_keyword(text_lower, intensifier + ' ' + keyword):
                    intensified = 0
                
                keyword_matches += total_matches
                score += (total_matches * emotion_data['weight']) + (intensified * emotion_data['weight'] * 1.5)
            
            emotion_scores[emotion] = score
        
        # Check for subtle emotions
        subtle_scores = {}
        for subtle_emotion, emotion_data in self.SUBTLE_EMOTIONS.items():
            score = 0
            for keyword in emotion_data['keywords']:
                pattern = r'\b' + re.escape(keyword) + r'\b'
                total_matches = len(re.findall(pattern, text_lower))
                
                # Check for negation
                if self._check_negation_before_keyword(text_lower, keyword):
                    total_matches = max(0, total_matches - 1)
                
                score += total_matches * emotion_data.get('weight', 1.0)
            if score > 0:
                subtle_scores[subtle_emotion] = score
        
        # Check for burnout
        burnout_score = 0
        for keyword in self.BURNOUT_INDICATORS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            burnout_score += matches
        
        # Use sentiment polarity to improve emotion detection
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        # Adjust scores based on sentiment
        if polarity < -0.5:
            emotion_scores['sad'] *= 1.3
            emotion_scores['anxious'] *= 1.2
            emotion_scores['stressed'] *= 1.2
        elif polarity > 0.5:
            emotion_scores['happy'] *= 1.3
            if 'burnout' in emotion_scores:
                emotion_scores['burnout'] *= 0.7  # Less likely if very positive
        
        # Check for evident burnout
        if burnout_score > 3 or (emotion_scores.get('stressed', 0) > 5 and polarity < -0.3):
            emotion_scores['burnout'] = max(emotion_scores.get('burnout', 0), burnout_score * 1.5)
        
        # If no strong emotion keywords found, use sentiment to infer
        max_score = max(emotion_scores.values()) if emotion_scores.values() else 0
        
        if max_score == 0:
            # No main emotion detected - check subtle emotions
            if subtle_scores:
                dominant_emotion = max(subtle_scores, key=subtle_scores.get)
                confidence = 0.4
            # Use sentiment to infer
            elif polarity < -0.3:
                dominant_emotion = 'sad'
                confidence = abs(polarity)
            elif polarity > 0.3:
                dominant_emotion = 'happy'
                confidence = polarity
            else:
                dominant_emotion = 'neutral'
                confidence = 0.5
        else:
            # Check if subtle emotions should override
            dominant_emotion = None
            if subtle_scores:
                max_subtle = max(subtle_scores, key=subtle_scores.get)
                if subtle_scores[max_subtle] > max_score * 0.6:
                    # Subtle emotion is significant - pair with main emotion or use as secondary
                    if emotion_scores.get('sad', 0) > emotion_scores.get('happy', 0):
                        dominant_emotion = max_subtle  # Subtle negative emotion
                    else:
                        dominant_emotion = max(emotion_scores, key=emotion_scores.get)
            
            if dominant_emotion is None:
                dominant_emotion = max(emotion_scores, key=emotion_scores.get)
            
            # Calculate confidence - handle both main and subtle emotions
            if dominant_emotion in emotion_scores:
                total_score = sum(emotion_scores.values())
                confidence = emotion_scores[dominant_emotion] / total_score if total_score > 0 else 0
            elif dominant_emotion in subtle_scores:
                # For subtle emotions, use a base confidence
                confidence = 0.5
            else:
                confidence = 0.4
            
            # Cap confidence at reasonable level
            confidence = min(confidence, 0.95)
            # Ensure minimum confidence
            if confidence < 0.4 and (sum(emotion_scores.values()) > 0 or sum(subtle_scores.values()) > 0):
                confidence = 0.4
        
        return {
            'emotion': dominant_emotion,
            'confidence': round(confidence, 2),
            'all_emotions': {k: round(v, 2) for k, v in emotion_scores.items()},
            'subtle_emotions': {k: round(v, 2) for k, v in subtle_scores.items()},
            'burnout_score': round(burnout_score, 2),
            'sentiment_polarity': polarity,
            'subjectivity': subjectivity
        }
    
    def detect_distress(self, text):
        text_lower = text.lower()
        distress_indicators = []
        critical_indicators = []
        
        # Check for critical distress keywords with negation handling
        for keyword in self.CRITICAL_DISTRESS_KEYWORDS:
            pattern = r'\b' + keyword.replace(' ', r'\s+') + r'\b'
            if re.search(pattern, text_lower) and not self._check_negation_before_keyword(text_lower, keyword):
                critical_indicators.append(keyword)
                distress_indicators.append(keyword)
        
        # Check for high-risk distress keywords
        for keyword in self.HIGH_RISK_DISTRESS_KEYWORDS:
            pattern = r'\b' + keyword.replace(' ', r'\s+') + r'\b'
            if re.search(pattern, text_lower) and keyword not in distress_indicators:
                if not self._check_negation_before_keyword(text_lower, keyword):
                    distress_indicators.append(keyword)
        
        # Calculate severity with improved weighting
        critical_count = len(critical_indicators)
        risky_count = len(distress_indicators) - critical_count
        
        # Improved distress score calculation with better calibration
        # Critical keywords are weighted at 1.0, high-risk at 0.4
        distress_score = (critical_count * 1.0) + (risky_count * 0.4)
        
        # Normalize to 0-1 scale using sigmoid-like curve for better sensitivity
        if distress_score == 0:
            distress_score = 0.0
        elif distress_score < 1:
            distress_score = min(distress_score, 0.5)
        elif distress_score < 2:
            distress_score = min(0.5 + (distress_score - 1) * 0.25, 0.75)
        else:
            distress_score = min(0.75 + (distress_score - 2) * 0.125, 1.0)
        
        is_critical = critical_count > 0
        
        # Get subjectivity from TextBlob for additional context
        blob = TextBlob(text)
        subjectivity = blob.sentiment.subjectivity
        
        # Determine severity more accurately
        if is_critical:
            severity = 'Critical'
        elif distress_score > 0.6:
            severity = 'High'
        elif distress_score > 0.3:
            severity = 'Medium'
        else:
            severity = 'Low'
        
        return {
            'distress_score': round(distress_score, 2),
            'indicators': distress_indicators,
            'critical_indicators': critical_indicators,
            'is_critical': is_critical,
            'subjectivity': subjectivity,
            'severity': severity
        }
    
    def calculate_risk_level(self, sentiment_score, emotion, distress_data, text_length, additional_analysis=None):
        risk_score = 50
        # ===== SENTIMENT ANALYSIS (Most Important - Should drive ~60% of variance) =====
        # Improved calibration based on actual sentiment ranges
        if sentiment_score < -0.9:
            risk_score += 32  # Extremely negative (-0.9 to -1.0)
        elif sentiment_score < -0.7:
            risk_score += 26  # Very negative (-0.7 to -0.9)
        elif sentiment_score < -0.5:
            risk_score += 18  # Moderately negative (-0.5 to -0.7)
        elif sentiment_score < -0.3:
            risk_score += 10  # Somewhat negative (-0.3 to -0.5)
        elif sentiment_score < -0.1:
            risk_score += 4   # Slightly negative (-0.1 to -0.3)
        elif sentiment_score < 0:
            risk_score += 1   # Marginally negative
        elif sentiment_score > 0.6:
            risk_score -= 20  # Strong positive: -20 points
        elif sentiment_score > 0.4:
            risk_score -= 14  # Moderately positive: -14 points
        elif sentiment_score > 0.2:
            risk_score -= 8   # Somewhat positive: -8 points
        # ===== EMOTION ANALYSIS (Moderate weight) =====
        # Refined weights based on actual mental health risk profiles
        if emotion == 'burnout':
            risk_score += 10  # Burnout is very high risk
        elif emotion == 'anxious':
            risk_score += 8   # Anxiety is high risk
        elif emotion == 'sad':
            risk_score += 5   # Sadness is concerning
        elif emotion == 'stressed':
            risk_score += 6   # Stress is significant
        elif emotion == 'angry':
            risk_score += 2   # Anger alone is lower risk
        elif emotion == 'happy':
            risk_score -= 15  # Happiness significantly reduces risk
        elif emotion == 'growth':
            risk_score -= 10  # Growth is strongly positive
        # ===== DISTRESS INDICATORS (Critical - highest priority) =====
        # Improved scoring for distress indicators
        if distress_data['is_critical']:
            risk_score += 45  # Critical keywords = IMMEDIATE RISK
        elif distress_data['distress_score'] > 0.6:
            risk_score += 22  # Very high distress indicators
        elif distress_data['distress_score'] > 0.4:
            risk_score += 14  # High distress indicators
        elif distress_data['distress_score'] > 0.2:
            risk_score += 8   # Moderate distress indicators
        elif distress_data['distress_score'] > 0.1:
            risk_score += 3   # Some distress indicators
        # ===== ADDITIONAL ANALYSIS FACTORS (if provided) =====
        if additional_analysis:
            # CRITICAL PATTERN DETECTION - New high-risk indicators
            # Combined crisis factors (multiple critical patterns detected)
            if additional_analysis.get('combined_crisis_factors'):
                risk_score += 20  # IMMEDIATE ATTENTION REQUIRED
            
            # Self-worth collapse (extremely high risk)
            if additional_analysis.get('self_worth_collapse_detected'):
                risk_score += 16  # Very high risk indicator for suicide
            
            # Burden belief (pre-suicide warning sign)
            if additional_analysis.get('burden_belief_detected'):
                risk_score += 14  # Pre-suicide warning - reaching out is critical
            
            # Crisis escalation (rapid worsening)
            if additional_analysis.get('crisis_escalation_detected'):
                risk_score += 16  # Situation spiraling - immediate risk
            
            # Emotional numbness (particularly dangerous when combined with sadness)
            if additional_analysis.get('numbness_detected'):
                if additional_analysis.get('subtle_sadness_detected'):
                    risk_score += 12  # Numbness + sadness = severe apathy risk
                else:
                    risk_score += 6   # Numbness alone = moderate concern
            
            # Burnout pattern detection
            if additional_analysis.get('burnout_detected'):
                risk_score += 14
            
            # Subtle sadness (apathy, numbness, withdrawal)
            if additional_analysis.get('subtle_sadness_detected'):
                risk_score += 10
            
            # No self-awareness or positive growth
            if not additional_analysis.get('self_awareness_detected') and sentiment_score < -0.2:
                risk_score += 4
            
            # Positive growth and insights reduce risk
            if additional_analysis.get('growth_and_insight_detected'):
                risk_score -= 12
            
            # Emotional closure/acceptance reduces risk
            if additional_analysis.get('closure_detected'):
                risk_score -= 8
            
            # Negative transitions increase risk
            if additional_analysis.get('negative_transition_detected'):
                risk_score += 7
        
        # ===== TEXT CHARACTERISTICS =====
        # Very short intense text (could indicate crisis)
        if text_length < 15 and sentiment_score < -0.5:
            risk_score += 4
        
        # Very long rumination pattern
        if text_length > 800 and sentiment_score < -0.3:
            risk_score += 3
        
        # ===== SUBJECTIVITY MODIFIER =====
        # Highly emotional/personal text with negative sentiment = higher risk
        if 'subjectivity' in distress_data:
            subjectivity = distress_data['subjectivity']
            if subjectivity > 0.8 and sentiment_score < -0.4:
                risk_score += 3
        # ===== NORMALIZE TO 0-100 SCALE =====
        risk_score = max(0, min(100, risk_score))  # Clamp between 0-100
        
        # ===== MAP TO RISK LEVELS WITH IMPROVED CALIBRATION =====
        # Adjusted thresholds based on improved analysis:
        # Low Risk: 0-40 (positive or mostly neutral sentiment, happy/growth emotions)
        # Medium Risk: 40-60 (negative sentiment, sadness/anxiety, some concerning indicators)
        # High Risk: 60-78 (very negative, multiple emotional distress, or concerning patterns)
        # Critical Risk: 78+ (extreme distress, critical keywords, dangerous indicators)
        
        if risk_score >= 78:
            return 'Critical Risk'
        elif risk_score >= 60:
            return 'High Risk'
        elif risk_score >= 40:
            return 'Medium Risk'
        else:
            return 'Low Risk'
    
    def analyze_full(self, text):
        sentiment = self.analyze_sentiment(text)
        emotion = self.detect_emotion(text)
        distress = self.detect_distress(text)
        
        # Original analysis methods
        emotional_transitions = self.detect_emotional_transitions(text)
        self_awareness = self.detect_self_awareness(text)
        growth = self.detect_growth_and_insights(text)
        closure = self.detect_closure(text)
        burnout = self.detect_burnout_pattern(text)
        subtle_sadness = self.detect_subtle_sadness(text)
        
        # New critical pattern detection methods
        emotional_numbness = self.detect_emotional_numbness(text)
        self_worth_collapse = self.detect_self_worth_collapse(text)
        burden_belief = self.detect_burden_belief(text)
        crisis_escalation = self.detect_crisis_escalation(text)
        enhanced_burnout = self.detect_enhanced_burnout(text)
        
        # Prepare additional analysis data for risk calculation
        additional_analysis = {
            'burnout_detected': burnout['burnout_detected'],
            'subtle_sadness_detected': subtle_sadness['subtle_sadness_detected'],
            'self_awareness_detected': self_awareness['is_self_aware'],
            'growth_and_insight_detected': growth['growth_detected'] or growth['insight_detected'],
            'closure_detected': closure['closure_detected'],
            'negative_transition_detected': 'deterioration' in emotional_transitions['transitions'],
            'numbness_detected': emotional_numbness['numbness_detected'],
            'self_worth_collapse_detected': self_worth_collapse['self_worth_collapse_detected'],
            'burden_belief_detected': burden_belief['burden_belief_detected'],
            'crisis_escalation_detected': crisis_escalation['crisis_escalation_detected'],
            'combined_crisis_factors': self_worth_collapse.get('is_critical', False) or burden_belief.get('is_critical', False) or crisis_escalation.get('is_critical', False)
        }
        
        risk_level = self.calculate_risk_level(
            sentiment['score'],
            emotion['emotion'],
            distress,
            len(text),
            additional_analysis
        )
        
        return {
            'sentiment': sentiment,
            'emotion': emotion,
            'distress': distress,
            'transitions': emotional_transitions,
            'self_awareness': self_awareness,
            'growth': growth,
            'closure': closure,
            'burnout': burnout,
            'subtle_sadness': subtle_sadness,
            'emotional_numbness': emotional_numbness,
            'self_worth_collapse': self_worth_collapse,
            'burden_belief': burden_belief,
            'crisis_escalation': crisis_escalation,
            'enhanced_burnout': enhanced_burnout,
            'risk_level': risk_level,
            'word_count': len(text.split())
        }
    
    def detect_triggers(self, text):
        text_lower = text.lower()
        detected_triggers = {}
        trigger_categories = []
        
        for category, trigger_data in self.TRIGGER_WORDS.items():
            found_triggers = []
            
            for keyword in trigger_data['keywords']:
                # Create word boundary pattern to match whole words/phrases
                pattern = r'\b' + keyword.replace(' ', r'\s+') + r'\b'
                if re.search(pattern, text_lower):
                    found_triggers.append(keyword)
            
            if found_triggers:
                detected_triggers[category] = {
                    'triggers': list(set(found_triggers)),  # Remove duplicates
                    'severity': trigger_data['severity'],
                    'support': trigger_data['support'],
                    'count': len(found_triggers)
                }
                trigger_categories.append(category)
        
        # Determine overall trigger severity
        severity_levels = ['low', 'medium', 'high', 'critical']
        overall_severity = 'low'
        if detected_triggers:
            severities = [detected_triggers[cat]['severity'] for cat in detected_triggers]
            # Get the highest severity
            for severity in ['critical', 'high', 'medium']:
                if severity in severities:
                    overall_severity = severity
                    break
        
        return {
            'detected': len(trigger_categories) > 0,
            'categories': trigger_categories,
            'triggers': detected_triggers,
            'overall_severity': overall_severity,
            'total_trigger_mentions': sum(detected_triggers.get(cat, {}).get('count', 0) for cat in self.TRIGGER_WORDS)
        }
    
    def get_trigger_support_resources(self, trigger_categories):
        resources = {
            'trauma': {
                'hotline': 'RAINN: 1-800-656-4673',
                'description': 'National Sexual Assault Hotline'
            },
            'self_harm': {
                'hotline': 'Crisis Text Line: Text HOME to 741741',
                'description': 'Crisis support via text'
            },
            'eating_disorder': {
                'hotline': 'NEDA: 1-800-931-2237',
                'description': 'National Eating Disorders Association'
            },
            'substance_use': {
                'hotline': 'SAMHSA: 1-800-662-4357',
                'description': 'Substance Abuse & Mental Health Services'
            },
            'relationship_crisis': {
                'hotline': 'National Domestic Violence Hotline: 1-800-799-7233',
                'description': 'Support for domestic violence'
            },
            'work_academic': {
                'hotline': 'University/School Counseling Services',
                'description': 'Free mental health support for students'
            },
            'health_concerns': {
                'hotline': 'Your Healthcare Provider',
                'description': 'Mental health support during medical challenges'
            },
            'loss_grief': {
                'hotline': 'GriefShare: Find local support groups',
                'description': 'Grief support and counseling services'
            },
            'financial': {
                'hotline': 'NFCC: 1-800-388-2227',
                'description': 'National Foundation for Credit Counseling'
            },
            'isolation': {
                'hotline': 'Crisis Text Line: Text HOME to 741741',
                'description': 'Someone to talk to 24/7'
            }
        }
        
        support_list = []
        for category in trigger_categories:
            if category in resources:
                support_list.append(resources[category])
        
        return support_list
    
    def detect_emotional_transitions(self, text):
        text_lower = text.lower()
        transitions = {}
        
        for transition_type, indicators in self.EMOTIONAL_TRANSITION.items():
            found = []
            for indicator in indicators:
                pattern = r'\b' + re.escape(indicator) + r'\b'
                if re.search(pattern, text_lower):
                    found.append(indicator)
            if found:
                transitions[transition_type] = found
        
        return {
            'detected': len(transitions) > 0,
            'transitions': transitions,
            'primary_transition': max(transitions.keys()) if transitions else None
        }
    
    def detect_self_awareness(self, text):
        text_lower = text.lower()
        
        # Self-awareness keywords
        awareness_keywords = [
            'i realize', 'i understand', 'i see now', 'i\'ve learned', 'i know', 'i notice',
            'i\'m noticing', 'i\'m aware', 'i recognized', 'i recognize', 'i see', 'aware of',
            'conscious of', 'understand myself', 'know myself', 'my pattern', 'my tendency',
            'my issue', 'i need to', 'i should', 'i want to grow'
        ]
        
        awareness_score = 0
        found_indicators = []
        
        for keyword in awareness_keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            if matches > 0:
                awareness_score += matches
                found_indicators.append(keyword)
        
        return {
            'self_awareness_score': awareness_score,
            'indicators': list(set(found_indicators)),
            'is_self_aware': awareness_score > 0
        }
    
    def detect_growth_and_insights(self, text):
        text_lower = text.lower()
        
        growth_found = []
        insight_found = []
        
        for keyword in self.GROWTH_INDICATORS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text_lower):
                growth_found.append(keyword)
        
        # Insight specific phrases
        insight_keywords = [
            'understand', 'realize', 'learned', 'important', 'meaning', 'purpose',
            'why', 'finally see', 'makes sense', 'i see the connection', 'the real issue',
            'it\'s about', 'the truth is', 'what i didn\'t see'
        ]
        
        for keyword in insight_keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text_lower):
                insight_found.append(keyword)
        
        return {
            'growth_detected': len(growth_found) > 0,
            'insight_detected': len(insight_found) > 0,
            'growth_indicators': growth_found,
            'insight_indicators': insight_found,
            'growth_and_insight_score': len(growth_found) + len(insight_found)
        }
    
    def detect_closure(self, text):
        text_lower = text.lower()
        
        closure_found = []
        for indicator in self.CLOSURE_INDICATORS:
            pattern = r'\b' + re.escape(indicator) + r'\b'
            if re.search(pattern, text_lower):
                closure_found.append(indicator)
        
        return {
            'closure_detected': len(closure_found) > 0,
            'indicators': closure_found,
            'closure_score': len(closure_found)
        }
    
    def detect_burnout_pattern(self, text):
        text_lower = text.lower()
        
        # Emotional exhaustion
        exhaustion_keywords = ['exhausted', 'drained', 'tired', 'no energy', 'fatigued', 'worn out',
                              'burned out', 'can\'t do this', 'overwhelming', 'depleted']
        
        # Depersonalization/cynicism
        depersonalization_keywords = ['numb', 'disconnected', 'mechanical', 'robotic', 'going through motions',
                                      'cynical', 'detached', 'don\'t care', 'who cares', 'whatever']
        
        # Reduced effectiveness
        ineffectiveness_keywords = ['failing', 'can\'t focus', 'brain fog', 'ineffective', 'not productive',
                                   'losing motivation', 'procrastinating', 'can\'t get anything done']
        
        exhaustion_count = 0
        for k in exhaustion_keywords:
            pattern = r'\b' + re.escape(k) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            if matches > 0 and self._check_negation_before_keyword(text_lower, k):
                matches = max(0, matches - 1)
            exhaustion_count += matches
        
        depersonalization_count = 0
        for k in depersonalization_keywords:
            pattern = r'\b' + re.escape(k) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            if matches > 0 and self._check_negation_before_keyword(text_lower, k):
                matches = max(0, matches - 1)
            depersonalization_count += matches
        
        ineffectiveness_count = 0
        for k in ineffectiveness_keywords:
            pattern = r'\b' + re.escape(k) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            if matches > 0 and self._check_negation_before_keyword(text_lower, k):
                matches = max(0, matches - 1)
            ineffectiveness_count += matches
        
        burnout_indicators = []
        if exhaustion_count > 0:
            burnout_indicators.append(f'Emotional Exhaustion ({exhaustion_count})')
        if depersonalization_count > 0:
            burnout_indicators.append(f'Depersonalization ({depersonalization_count})')
        if ineffectiveness_count > 0:
            burnout_indicators.append(f'Reduced Effectiveness ({ineffectiveness_count})')
        
        # Improved burnout score with better weighting
        burnout_score = (exhaustion_count * 0.45) + (depersonalization_count * 0.40) + (ineffectiveness_count * 0.15)
        
        return {
            'burnout_detected': burnout_score > 2.0,
            'burnout_score': round(burnout_score, 2),
            'indicators': burnout_indicators,
            'exhaustion_level': exhaustion_count,
            'depersonalization_level': depersonalization_count,
            'effectiveness_level': ineffectiveness_count
        }
    
    def detect_subtle_sadness(self, text):
        text_lower = text.lower()
        
        # Apathy keywords
        apathy_keywords = ['don\'t care', 'don\'t feel', 'numb', 'empty', 'nothing matters',
                          'doesn\'t matter', 'pointless', 'what\'s the point', 'so what',
                          'whatever', 'i don\'t know', 'i don\'t care']
        
        # Withdrawal keywords
        withdrawal_keywords = ['withdrawn', 'alone', 'isolated', 'staying in', 'avoided',
                              'didn\'t want to', 'closed off', 'can\'t relate', 'disconnected']
        
        apathy_count = 0
        for k in apathy_keywords:
            pattern = r'\b' + re.escape(k) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            
            # Check for negation
            if matches > 0 and self._check_negation_before_keyword(text_lower, k):
                matches = max(0, matches - 1)
            
            apathy_count += matches
        
        withdrawal_count = 0
        for k in withdrawal_keywords:
            pattern = r'\b' + re.escape(k) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            
            # Check for negation
            if matches > 0 and self._check_negation_before_keyword(text_lower, k):
                matches = max(0, matches - 1)
            
            withdrawal_count += matches
        
        total_score = apathy_count + withdrawal_count
        
        return {
            'subtle_sadness_detected': total_score > 1,
            'apathy_level': apathy_count,
            'withdrawal_level': withdrawal_count,
            'total_subtle_sadness_score': total_score
        }
    
    def detect_emotional_numbness(self, text):
        text_lower = text.lower()
        
        numbness_count = 0
        for keyword in self.NUMBNESS_INDICATORS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            
            # Check for negation - "not numb" shouldn't count as numbness
            if matches > 0 and self._check_negation_before_keyword(text_lower, keyword):
                matches = max(0, matches - 1)
            
            numbness_count += matches
        
        # Improved severity classification
        if numbness_count > 3:
            severity = 'high'
        elif numbness_count > 1:
            severity = 'medium'
        elif numbness_count > 0:
            severity = 'low'
        else:
            severity = 'none'
        
        return {
            'numbness_detected': numbness_count > 0,
            'numbness_score': numbness_count,
            'severity': severity
        }
    
    def detect_self_worth_collapse(self, text):
        text_lower = text.lower()
        
        worth_collapse_count = 0
        for keyword in self.SELF_WORTH_COLLAPSE_INDICATORS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            
            # Check for negation - "not worthless" is very different from "worthless"
            if matches > 0 and self._check_negation_before_keyword(text_lower, keyword):
                matches = max(0, matches - 1)
            
            worth_collapse_count += matches
        
        # Improved severity thresholds
        if worth_collapse_count > 4:
            severity = 'critical'
            is_critical = True
        elif worth_collapse_count > 2:
            severity = 'high'
            is_critical = True
        elif worth_collapse_count > 0:
            severity = 'medium'
            is_critical = False
        else:
            severity = 'low'
            is_critical = False
        
        return {
            'self_worth_collapse_detected': worth_collapse_count > 1,
            'self_worth_score': worth_collapse_count,
            'is_critical': is_critical,
            'severity': severity
        }
    
    def detect_burden_belief(self, text):
        text_lower = text.lower()
        
        burden_count = 0
        for keyword in self.BURDEN_BELIEF_INDICATORS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            
            # Check for negation
            if matches > 0 and self._check_negation_before_keyword(text_lower, keyword):
                matches = max(0, matches - 1)
            
            burden_count += matches
        
        # Improved threshold calibration
        if burden_count > 3:
            severity = 'critical'
            is_critical = True
        elif burden_count > 1:
            severity = 'high'
            is_critical = True
        elif burden_count > 0:
            severity = 'medium'
            is_critical = False
        else:
            severity = 'low'
            is_critical = False
        
        return {
            'burden_belief_detected': burden_count > 0,
            'burden_score': burden_count,
            'is_critical': is_critical,
            'severity': severity
        }
    
    def detect_crisis_escalation(self, text):
        text_lower = text.lower()
        
        escalation_count = 0
        for keyword in self.CRISIS_ESCALATION_INDICATORS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            
            # Check for negation
            if matches > 0 and self._check_negation_before_keyword(text_lower, keyword):
                matches = max(0, matches - 1)
            
            escalation_count += matches
        
        # Also check for intensified self-harm indicators
        harm_escalation_count = 0
        for keyword in self.INCREASED_HARM_INDICATORS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            
            # Check for negation
            if matches > 0 and self._check_negation_before_keyword(text_lower, keyword):
                matches = max(0, matches - 1)
            
            harm_escalation_count += matches
        
        total_escalation = escalation_count + (harm_escalation_count * 1.5)
        
        # Improved severity thresholds
        if total_escalation > 3:
            severity = 'critical'
            is_critical = True
        elif total_escalation > 1:
            severity = 'high'
            is_critical = True
        elif total_escalation > 0:
            severity = 'medium'
            is_critical = False
        else:
            severity = 'low'
            is_critical = False
        
        return {
            'crisis_escalation_detected': total_escalation > 0,
            'escalation_score': round(total_escalation, 1),
            'is_critical': is_critical,
            'situation_escalation': escalation_count,
            'harm_escalation': harm_escalation_count,
            'severity': severity
        }
    
    def detect_enhanced_burnout(self, text):
        text_lower = text.lower()
        
        # Emotional exhaustion
        exhaustion_keywords = ['exhausted', 'drained', 'tired', 'no energy', 'fatigued', 'worn out',
                              'burned out', 'can\'t do this', 'overwhelming', 'depleted', 'wiped out',
                              'running on fumes', 'tank is empty', 'completely spent']
        
        # Depersonalization/cynicism
        depersonalization_keywords = ['numb', 'disconnected', 'mechanical', 'robotic', 'going through motions',
                                      'cynical', 'detached', 'don\'t care', 'who cares', 'whatever',
                                      'lost all feeling', 'dead inside', 'empty shell']
        
        # Reduced effectiveness
        ineffectiveness_keywords = ['failing', 'can\'t focus', 'brain fog', 'ineffective', 'not productive',
                                   'losing motivation', 'procrastinating', 'can\'t get anything done',
                                   'nothing works', 'can\'t think straight', 'mentally blocked']
        
        # Crisis-level burnout
        crisis_burnout_keywords = ['total burnout', 'complete breakdown', 'system failure', 'complete collapse',
                                  'nothing left to give', 'completely destroyed', 'beyond repair']
        
        exhaustion_count = sum(len(re.findall(r'\b' + re.escape(k) + r'\b', text_lower)) 
                              for k in exhaustion_keywords)
        depersonalization_count = sum(len(re.findall(r'\b' + re.escape(k) + r'\b', text_lower))
                                     for k in depersonalization_keywords)
        ineffectiveness_count = sum(len(re.findall(r'\b' + re.escape(k) + r'\b', text_lower))
                                   for k in ineffectiveness_keywords)
        crisis_burnout_count = sum(len(re.findall(r'\b' + re.escape(k) + r'\b', text_lower))
                                  for k in crisis_burnout_keywords)
        
        burnout_indicators = []
        if exhaustion_count > 0:
            burnout_indicators.append(f'Severe Exhaustion ({exhaustion_count})')
        if depersonalization_count > 0:
            burnout_indicators.append(f'Depersonalization ({depersonalization_count})')
        if ineffectiveness_count > 0:
            burnout_indicators.append(f'Loss of Effectiveness ({ineffectiveness_count})')
        
        burnout_score = (exhaustion_count * 0.4) + (depersonalization_count * 0.35) + (ineffectiveness_count * 0.25)
        total_score = burnout_score + (crisis_burnout_count * 2.0)
        
        return {
            'burnout_detected': burnout_score > 1.5,
            'crisis_burnout_detected': crisis_burnout_count > 0,
            'burnout_score': round(burnout_score, 2),
            'total_burnout_score': round(total_score, 2),
            'indicators': burnout_indicators,
            'exhaustion_level': exhaustion_count,
            'depersonalization_level': depersonalization_count,
            'effectiveness_level': ineffectiveness_count,
            'is_critical': crisis_burnout_count > 0
        }
    
    def get_self_care_suggestions(self, emotion, risk_level='Medium Risk'):
        base_suggestions = {
            'happy': {
                'Low Risk': [
                    '🎵 Listen to uplifting music and share your joy with someone you care about',
                    '✨ Celebrate this moment - you deserve to feel good! Consider journaling what made you happy',
                    '🌟 Channel this positive energy into activities you love or helping others',
                    '💫 Practice gratitude by writing down three things you\'re grateful for today'
                ],
                'Medium Risk': [
                    '✨ Hold onto this positive feeling - it\'s valuable. Share it with someone you trust',
                    '🌟 Use this good moment to do something kind for yourself or others',
                    '💫 Try to anchor this feeling - what made today better?'
                ],
                'High Risk': [
                    '✨ Appreciate this moment of relief. These moments matter.',
                    '🌟 Consider doing something gentle that brings you peace',
                ],
                'Critical Risk': [
                    '💚 Hold on to moments like this. You matter and your feelings matter.',
                    '🌟 Please reach out to someone right now - crisis support is available'
                ]
            },
            'sad': {
                'Low Risk': [
                    '🤗 Be gentle with yourself - sadness is a normal emotion. Allow yourself to feel it',
                    '👥 Reach out to a trusted friend or family member. Sharing helps lighten the load',
                    '🌿 Take a gentle walk in nature, or spend quiet time with something comforting',
                    '💭 Practice self-compassion: treat yourself as you would a good friend going through this',
                    '📝 Write about what you\'re feeling. Sometimes expressing sadness helps us understand it better'
                ],
                'Medium Risk': [
                    '💙 Your sadness deserves attention. Please reach out to someone you trust',
                    '🌿 Try something soothing: warm tea, nature, a comfort activity',
                    '👥 Connection helps - could you text or call someone today?',
                    '📝 Writing down your feelings might help create space around them'
                ],
                'High Risk': [
                    '💙 You\'re experiencing real pain. Please talk to someone - a friend, family, or counselor',
                    '📞 Consider calling a supportive person right now, or text a therapist/counselor',
                    '🆘 Resources: Crisis Text Line (text HOME to 741741) is available 24/7',
                    '🤝 You don\'t have to go through this alone - support is available'
                ],
                'Critical Risk': [
                    '🆘 If you\'re having thoughts of self-harm, please reach out NOW:',
                    '📞 National Suicide Prevention Lifeline: 1-800-273-8255',
                    '📱 Crisis Text Line: Text HOME to 741741',
                    '🚗 Emergency: Call 911 or go to nearest emergency room',
                    '💚 Your life has value, even if you can\'t see it right now'
                ]
            },
            'angry': {
                'Low Risk': [
                    '🌬️ Take slow, deep breaths. Try breathing in for 4 counts, holding for 4, exhaling for 4',
                    '🏃 Channel your energy into physical activity - go for a run, do yoga, or stretch',
                    '✍️ Journal your frustrations without filtering. Let it all out on paper',
                    '🎨 Engage in creative outlets like art, music, or writing to express your feelings',
                    '🛑 Take a break from the situation. Step away and return when you\'ve calmed down'
                ],
                'Medium Risk': [
                    '🌬️ Your anger is valid. Use grounding techniques to help manage it',
                    '🏃 Physical activity can help - a walk, dancing, or any movement',
                    '✍️ Write down what you\'re angry about - no filter needed',
                    '🛑 Creating distance from the trigger situation can help you think more clearly'
                ],
                'High Risk': [
                    '⚠️ Intense anger needs careful handling. Please reach out to someone',
                    '🌬️ Use grounding: name 5 things you see, 4 you feel physically, 3 you hear, 2 you smell, 1 you taste',
                    '📞 A counselor or therapist can help you work through this anger safely',
                    '🆘 If you\'re worried about losing control, please reach out to a professional'
                ],
                'Critical Risk': [
                    '🆘 If you\'re concerned about harming yourself or others:',
                    '📞 National Crisis Hotline: 1-800-273-8255',
                    '🚗 Emergency: Call 911',
                    '💚 Professional support can help - please reach out now'
                ]
            },
            'anxious': {
                'Low Risk': [
                    '🧘 Practice grounding techniques: name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste',
                    '🌬️ Do box breathing: breathe in for 4 counts, hold for 4, exhale for 4, hold for 4. Repeat 5 times',
                    '🎯 Focus on what you can control right now, one small task at a time',
                    '📱 Limit news and social media. Instead, choose calming content or unplug for a bit',
                    '🧩 Try a mindfulness or meditation app. Even 5-10 minutes can help ease anxiety'
                ],
                'Medium Risk': [
                    '🧘 Anxiety is treatable. Use grounding techniques to calm your nervous system',
                    '🌬️ Box breathing can help: 4 in, 4 hold, 4 out, 4 hold',
                    '📱 Step away from anxiety triggers - news, social media, stressful conversations',
                    '🧩 Meditation, even 5 minutes, can help reset your nervous system'
                ],
                'High Risk': [
                    '🆘 Severe anxiety needs support. Please reach out to a mental health professional',
                    '🧘 Grounding is important: focus on the 5 senses - what\'s real around you right now',
                    '📞 A therapist or doctor can help determine if medication or specialized therapy would help',
                    '💙 You\'re not alone - anxiety is treatable'
                ],
                'Critical Risk': [
                    '🆘 Overwhelming anxiety may indicate you need immediate professional support:',
                    '📞 Crisis Text Line: Text HOME to 741741',
                    '📞 National Crisis Hotline: 1-800-273-8255',
                    '🏥 Consider going to an urgent care or ER if you\'re in crisis',
                    '💚 Please reach out to your doctor or a crisis counselor NOW'
                ]
            },
            'stressed': {
                'Low Risk': [
                    '🌬️ Take a moment to breathe and assess what\'s in your control',
                    '🎯 Break your tasks into smaller, manageable steps',
                    '⏸️ Take regular breaks - even 5 minutes of stepping away helps',
                    '🧘 A short walk or stretching can relieve physical stress',
                    '💬 Talk to someone about what\'s stressing you'
                ],
                'Medium Risk': [
                    '⚠️ Ongoing stress needs attention. Please prioritize self-care',
                    '🎯 What can you let go of or postpone? Not everything is urgent',
                    '👥 Talking to someone can help lighten the load',
                    '🧘 Daily relaxation (even 10 minutes) makes a difference',
                    '💤 Make sure you\'re getting adequate sleep'
                ],
                'High Risk': [
                    '🆘 Chronic stress is affecting you. Please seek professional support',
                    '📞 Talk to your doctor or a therapist about what you\'re experiencing',
                    '🧘 Stress management techniques: meditation, yoga, or counseling can help',
                    '💙 Don\'t wait - managing stress early prevents burnout',
                    '🆘 Resources: SAMHSA 1-800-662-4357 for mental health support'
                ],
                'Critical Risk': [
                    '🆘 If stress is leading to thoughts of self-harm:',
                    '📞 Crisis Text Line: Text HOME to 741741',
                    '📞 National Crisis Hotline: 1-800-273-8255',
                    '🏥 Please consider going to an ER or calling 911',
                    '💚 Help is available - please reach out NOW'
                ]
            },
            'burnout': {
                'Low Risk': [
                    '⚠️ Signs of burnout - time to prioritize recovery',
                    '⏸️ Give yourself permission to rest without guilt',
                    '🧘 Simple activities: sitting quietly, gentle stretching, breathing',
                    '🛑 Set boundaries - limit work/responsibility for a bit',
                    '💤 Sleep is essential for recovery'
                ],
                'Medium Risk': [
                    '⚠️ Burnout is serious and needs attention',
                    '📞 Please talk to a healthcare provider about what you\'re experiencing',
                    '🧘 Stress reduction is critical: meditation, yoga, or therapy',
                    '🛑 Consider taking time off or reducing responsibilities temporarily',
                    '💙 Recovery takes time - be patient with yourself'
                ],
                'High Risk': [
                    '🆘 You\'re experiencing severe burnout - professional help is needed',
                    '📞 See a doctor or therapist urgently - this impacts your health',
                    '🛑 Seriously consider taking time off work/school',
                    '🧘 Intensive recovery: therapy, stress management, potential medication',
                    '💙 Your wellbeing is more important than productivity'
                ],
                'Critical Risk': [
                    '🆘 Burnout combined with crisis thoughts requires immediate help:',
                    '📞 National Crisis Hotline: 1-800-273-8255',
                    '📞 Call your doctor or go to ER',
                    '🏥 Emergency support available - please reach out NOW',
                    '💚 You deserve support and recovery'
                ]
            },
            'growth': {
                'Low Risk': [
                    '🌟 Celebrating your growth - you\'re learning and evolving',
                    '📝 Journal about this insight - capture what you\'ve learned',
                    '✨ Share your growth with someone who supports you',
                    '💪 You\'re building resilience through these experiences',
                    '🌱 Keep nurturing this positive momentum'
                ],
                'Medium Risk': [
                    '🌟 Growth amidst challenges - that\'s real strength',
                    '📝 Your insights are valuable - write them down',
                    '💪 Notice how you\'re becoming more resilient',
                    '✨ This growth matters, even if overall sentiment is still mixed'
                ],
                'High Risk': [
                    '🌟 Growth even in difficulty shows your strength',
                    '📝 These insights and learning are important anchors',
                    '💪 You\'re surviving and learning - both matter',
                    '✨ Keep building on these positive realizations'
                ],
                'Critical Risk': [
                    '💫 Even in crisis, your voice and insights matter',
                    '📝 Keep connecting with what you\'re learning about yourself',
                    '🆘 Please reach out for professional support to process this'
                ]
            },
            'neutral': {
                'Low Risk': [
                    '✨ Take time to appreciate the present moment, even if it feels ordinary',
                    '🌱 Use this calm space to reflect on your recent experiences and feelings',
                    '💪 Consider establishing a small healthy habit - drink more water, stretch, or take a walk',
                    '📚 Explore something new that interests you, or revisit something you enjoy'
                ],
                'Medium Risk': [
                    '✨ Neutral space can be good for processing',
                    '🌱 Reflect on what you\'ve been through and what you\'ve learned',
                    '💪 Gentle self-care can help maintain this stability'
                ],
                'High Risk': [
                    '☯️ Neutral feelings amid turmoil - that\'s okay',
                    '🌱 Grounding in small, stable activities can help',
                    '💙 Consider talking to someone about your overall situation'
                ],
                'Critical Risk': [
                    '🆘 If numbness accompanies crisis thoughts, please reach out:',
                    '📞 National Crisis Hotline: 1-800-273-8255',
                    '🏥 Please contact a professional or emergency services'
                ]
            }
        }
        
        emotion_lower = emotion.lower() if emotion else 'neutral'
        risk_level_key = risk_level if risk_level in base_suggestions.get(emotion_lower, {}) else 'Medium Risk'
        
        return base_suggestions.get(emotion_lower, {}).get(risk_level_key, base_suggestions['neutral']['Medium Risk'])
    
    
    def get_risk_based_recommendations(self, analysis_result):
        risk_level = analysis_result.get('risk_level', 'Medium Risk')
        emotion = analysis_result.get('emotion', {}).get('emotion', 'neutral')
        burnout = analysis_result.get('burnout', {})
        subtle_sadness = analysis_result.get('subtle_sadness', {})
        growth = analysis_result.get('growth', {})
        distress = analysis_result.get('distress', {})
        transitions = analysis_result.get('transitions', {})
        
        # New critical pattern detections
        numbness = analysis_result.get('emotional_numbness', {})
        self_worth = analysis_result.get('self_worth_collapse', {})
        burden = analysis_result.get('burden_belief', {})
        crisis = analysis_result.get('crisis_escalation', {})
        enhanced_burnout = analysis_result.get('enhanced_burnout', {})
        
        recommendations = {
            'resource_links': [],
            'action_items': [],
            'warnings': [],
            'positive_notes': []
        }
        
        # ===== CRITICAL PATTERN WARNINGS - Highest Priority =====
        # Self-worth collapse (extremely dangerous)
        if self_worth.get('self_worth_collapse_detected') and self_worth.get('is_critical'):
            recommendations['warnings'].append('🚨 CRITICAL: Beliefs about your self-worth are at risk. This requires immediate professional support.')
            if risk_level != 'Critical Risk':
                risk_level = 'Critical Risk'  # Escalate if needed
            recommendations['resource_links'].extend([
                {'title': 'National Suicide Prevention Lifeline', 'hotline': '1-800-273-8255', 'type': 'suicide'},
                {'title': 'Crisis Text Line', 'hotline': 'Text HOME to 741741', 'type': 'crisis'},
                {'title': 'Emergency Services', 'hotline': '911', 'type': 'emergency'}
            ])
            recommendations['action_items'].extend([
                'Please reach out to a mental health professional immediately',
                'Talk to someone you trust about how you\'re feeling about yourself',
                'Remember: Your worth is not based on one moment or situation - perspective matters'
            ])
        
        # Burden belief (pre-suicide warning sign)
        if burden.get('burden_belief_detected') and burden.get('is_critical'):
            recommendations['warnings'].append('🚨 CRITICAL: You may be feeling like a burden to others. This is a warning sign that requires immediate help.')
            if risk_level != 'Critical Risk':
                risk_level = 'Critical Risk'  # Escalate if needed
            recommendations['resource_links'].extend([
                {'title': 'National Suicide Prevention Lifeline', 'hotline': '1-800-273-8255', 'type': 'suicide'},
                {'title': 'Crisis Text Line', 'hotline': 'Text HOME to 741741', 'type': 'crisis'},
                {'title': 'SAMHSA National Helpline', 'hotline': '1-800-662-4357', 'type': 'mental_health'}
            ])
            recommendations['action_items'].extend([
                'Call the National Suicide Prevention Lifeline (1-800-273-8255) - they\'re trained for this exact feeling',
                'Reach out to someone - you matter more than you realize right now',
                'Please talk to a mental health professional about these feelings'
            ])
        
        # Crisis escalation (rapid worsening)
        if crisis.get('crisis_escalation_detected') and crisis.get('is_critical'):
            recommendations['warnings'].append('🚨 ALERT: Your situation is escalating rapidly. Immediate support is needed.')
            if risk_level != 'Critical Risk':
                risk_level = 'Critical Risk'
            recommendations['resource_links'].extend([
                {'title': 'Crisis Text Line', 'hotline': 'Text HOME to 741741', 'type': 'crisis'},
                {'title': 'National Suicide Prevention Lifeline', 'hotline': '1-800-273-8255', 'type': 'suicide'},
                {'title': 'Emergency Services', 'hotline': '911', 'type': 'emergency'}
            ])
            recommendations['action_items'].extend([
                'Reach out for help NOW - don\'t wait for things to get worse',
                'Contact a crisis line or emergency services if in immediate danger',
                'Talk to a therapist or counselor as soon as possible'
            ])
        
        # Emotional numbness combined with sadness (dangerous apathy)
        if numbness.get('numbness_detected') and subtle_sadness.get('subtle_sadness_detected'):
            recommendations['warnings'].append('⚠️ Emotional numbness combined with sadness. This can lead to dangerous apathy if not addressed.')
            recommendations['action_items'].extend([
                'Please connect with someone - isolation intensifies numbness',
                'Consider therapy to address emotional disconnection',
                'Physical activity or nature can help reconnect with emotions'
            ])
        
        elif numbness.get('numbness_detected'):
            recommendations['warnings'].append('⚠️ You\'re experiencing emotional numbness or dissociation. This needs professional attention.')
            recommendations['action_items'].extend([
                'Talk to a mental health professional about dissociation',
                'Grounding techniques can help you reconnect with your body and emotions',
                'Reach out to someone - connection helps combat numbness'
            ])
        
        # ===== STANDARD RISK-BASED RESPONSE =====
        # Warnings and immediate resources
        if risk_level == 'Critical Risk':
            recommendations['warnings'].append('🚨 CRITICAL: Your entry indicates you may be in crisis.')
            recommendations['resource_links'].extend([
                {'title': 'National Suicide Prevention Lifeline', 'hotline': '1-800-273-8255', 'type': 'suicide'},
                {'title': 'Crisis Text Line', 'hotline': 'Text HOME to 741741', 'type': 'crisis'},
                {'title': 'Emergency Services', 'hotline': '911', 'type': 'emergency'}
            ])
            recommendations['action_items'].append('Please reach out to mental health professional or crisis service immediately')
        
        elif risk_level == 'High Risk':
            recommendations['warnings'].append('⚠️ HIGH RISK: You\'re experiencing significant emotional distress.')
            recommendations['resource_links'].extend([
                {'title': 'Crisis Text Line', 'hotline': 'Text HOME to 741741', 'type': 'crisis'},
                {'title': 'National Suicide Prevention Lifeline', 'hotline': '1-800-273-8255', 'type': 'suicide'}
            ])
            recommendations['action_items'].extend([
                'Consider talking to a mental health professional',
                'Reach out to someone you trust about how you\'re feeling'
            ])
        
        elif risk_level == 'Medium Risk':
            recommendations['action_items'].append('Consider talking to a counselor or trusted person about your feelings')
        
        # Specific patterns detected
        if burnout.get('burnout_detected'):
            recommendations['warnings'].append('⚠️ Signs of burnout detected. Recovery and rest are important.')
            recommendations['action_items'].extend([
                'Prioritize rest and recovery',
                'Consider taking time off if possible',
                'Talk to a healthcare provider about burnout'
            ])
        
        if subtle_sadness.get('subtle_sadness_detected'):
            recommendations['warnings'].append('You\'re showing signs of apathy or numbness. This is significant.')
            recommendations['action_items'].append('Reach out to someone - isolation can worsen these feelings')
        
        if distress.get('is_critical'):
            recommendations['warnings'].append('🚨 Critical distress indicators detected.')
            recommendations['resource_links'].extend([
                {'title': 'National Suicide Prevention Lifeline', 'hotline': '1-800-273-8255', 'type': 'suicide'},
                {'title': 'SAMHSA National Helpline', 'hotline': '1-800-662-4357', 'type': 'mental_health'},
                {'title': 'Crisis Text Line', 'hotline': 'Text HOME to 741741', 'type': 'crisis'}
            ])
        
        if transitions.get('transitions', {}).get('deterioration'):
            recommendations['warnings'].append('Your emotional state seems to be declining. Please reach out for support.')
        
        # Positive reinforcement
        if growth.get('growth_detected') or growth.get('insight_detected'):
            recommendations['positive_notes'].append(f'💡 Positive: You\'re showing growth and insight despite challenges.')
        
        if emotion == 'happy' or emotion == 'growth':
            recommendations['positive_notes'].append('✨ You\'re in a better emotional place - keep nurturing this.')
        
        # Specific recommendations by emotion
        if emotion == 'anxious' and risk_level != 'Low Risk':
            recommendations['action_items'].extend([
                'Try grounding techniques: 5-4-3-2-1 sensory method',
                'Consider speaking with a therapist about anxiety management'
            ])
        
        if emotion == 'burnout':
            recommendations['action_items'].extend([
                'Evaluate what\'s causing the burnout',
                'Set boundaries on work/responsibilities if possible',
                'Explore stress management or therapy'
            ])
        
        return recommendations
    
    def calculate_emotional_recovery_rate(self, entries):
        if not entries or len(entries) < 2:
            return {'recovery_rate': 0, 'analysis': 'Not enough data', 'average_recovery_days': 0, 'recovery_cycles': 0}
        
        # Sort entries by date
        sorted_entries = sorted(entries, key=lambda x: x.created_at)
        
        recovery_periods = []
        negative_start_idx = None
        
        for i, entry in enumerate(sorted_entries):
            sentiment_score = entry.sentiment_score
            
            if sentiment_score < -0.2 and negative_start_idx is None:
                negative_start_idx = i
            
            if negative_start_idx is not None and sentiment_score > 0.2:
                recovery_days = (entry.created_at - sorted_entries[negative_start_idx].created_at).days
                if recovery_days > 0:  # Only count actual time passages
                    recovery_periods.append(recovery_days)
                negative_start_idx = None  # Reset for next negative period
        
        if not recovery_periods:
            # No complete recovery cycles found
            # Check overall trend
            first_sentiment = sorted_entries[0].sentiment_score
            last_sentiment = sorted_entries[-1].sentiment_score
            sentiment_improvement = last_sentiment - first_sentiment
            
            return {
                'recovery_rate': max(0, min(100, (sentiment_improvement + 1) * 50)),
                'analysis': 'Pattern emerging - track more entries for better insights',
                'average_recovery_days': 0,
                'recovery_cycles': 0
            }
        
        # Calculate recovery metrics
        average_recovery_days = sum(recovery_periods) / len(recovery_periods)
        
        # Convert to recovery rate (percentage)
        # Faster recovery = higher rate
        # Formula: 100 / (1 + average_recovery_days / 7) - normalizes to 7-day baseline
        recovery_rate = 100 / (1 + average_recovery_days / 7)
        recovery_rate = round(min(100, max(0, recovery_rate)), 2)
        
        # Analyze sentiment trend
        recent_entries = sorted_entries[-5:] if len(sorted_entries) >= 5 else sorted_entries
        average_recent_sentiment = sum(e.sentiment_score for e in recent_entries) / len(recent_entries)
        
        trend = 'Improving' if average_recent_sentiment > 0 else ('Stable' if abs(average_recent_sentiment) < 0.2 else 'Declining')
        
        return {
            'recovery_rate': recovery_rate,
            'average_recovery_days': round(average_recovery_days, 1),
            'recovery_cycles': len(recovery_periods),
            'sentiment_trend': trend,
            'analysis': f'You\'ve had {len(recovery_periods)} recovery cycle(s). Average recovery time: {round(average_recovery_days, 1)} days.'
        }
    
    def calculate_weekly_summary(self, entries):
        from datetime import datetime, timedelta
        
        if not entries:
            return {'weekly_summary': 'No entries yet', 'data': None, 'entry_count': 0}
        
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        weekly_entries = [e for e in entries if e.created_at >= seven_days_ago]
        
        if not weekly_entries:
            weekly_entries = entries[-7:] if len(entries) >= 7 else entries
        
        if not weekly_entries:
            return {'weekly_summary': 'Not enough data', 'entry_count': 0}
        
        # Calculate aggregate statistics
        total_entries = len(weekly_entries)
        avg_sentiment = sum(e.sentiment_score for e in weekly_entries) / total_entries
        
        # Emotion distribution
        emotion_counts = {}
        for entry in weekly_entries:
            emotion = entry.emotion_label
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        dominant_emotion = max(emotion_counts, key=emotion_counts.get) if emotion_counts else 'neutral'
        
        # Risk level distribution
        risk_counts = {
            'Critical Risk': 0,
            'High Risk': 0,
            'Medium Risk': 0,
            'Low Risk': 0
        }
        
        for entry in weekly_entries:
            if entry.risk_level in risk_counts:
                risk_counts[entry.risk_level] += 1
        
        dominant_risk = max(risk_counts, key=risk_counts.get)
        
        # Sentiment trend (compare first 3 days vs last 3 days)
        if len(weekly_entries) >= 6:
            first_half_avg = sum(e.sentiment_score for e in weekly_entries[:3]) / 3
            second_half_avg = sum(e.sentiment_score for e in weekly_entries[-3:]) / 3
            sentiment_trend = 'Improving' if second_half_avg > first_half_avg else ('Declining' if second_half_avg < first_half_avg else 'Stable')
            improvement = second_half_avg - first_half_avg
        else:
            sentiment_trend = 'Stabilizing'
            improvement = 0
        
        # Generate weekly narrative summary
        if avg_sentiment > 0.3:
            overall_tone = 'mostly positive'
        elif avg_sentiment > 0:
            overall_tone = 'generally positive'
        elif avg_sentiment > -0.3:
            overall_tone = 'balanced'
        elif avg_sentiment > -0.6:
            overall_tone = 'somewhat challenging'
        else:
            overall_tone = 'quite challenging'
        
        summary_text = f"This week was {overall_tone}. You had {total_entries} journal entry/entries "
        summary_text += f"with dominant emotion being {dominant_emotion}. "
        summary_text += f"Your emotional sentiment is {sentiment_trend.lower()}. "
        
        if improvement > 0.2:
            summary_text += "Great news - your emotional state is improving!"
        elif improvement < -0.2:
            summary_text += "Your emotions have shifted recently. Consider reaching out for support."
        
        return {
            'weekly_summary': summary_text,
            'entry_count': total_entries,
            'average_sentiment': round(avg_sentiment, 2),
            'dominant_emotion': dominant_emotion,
            'dominant_risk': dominant_risk,
            'sentiment_trend': sentiment_trend,
            'emotion_distribution': emotion_counts,
            'risk_distribution': risk_counts,
            'sentiment_improvement': round(improvement, 2),
            'week_start': (datetime.utcnow() - timedelta(days=7)).strftime('%Y-%m-%d'),
            'week_end': datetime.utcnow().strftime('%Y-%m-%d')
        }
    
    def get_ai_response(self, text, analysis):
        emotion = analysis['emotion']['emotion']
        sentiment = analysis['sentiment']['score']
        risk_level = analysis['risk_level']
        
        # Base encouraging message
        responses = {
            'happy': "That's wonderful! 🌟 It sounds like you're experiencing positive emotions right now. "
                    "These moments are precious - take time to savor them. What made this day so good?",
            
            'sad': "Thank you for sharing your feelings. 💙 It's okay to feel sad sometimes - emotions are valid. "
                  "Remember that this feeling, while difficult, will eventually pass. Consider reaching out to someone you trust.",
            
            'angry': "It sounds like you're dealing with some frustration. 🔥 That's understandable. "
                    "Try channeling this energy into something constructive - whether that's physical activity, creative outlets, or problem-solving.",
            
            'anxious': "I hear that you're feeling anxious right now. 🌊 That can be really overwhelming. "
                      "Remember: you've gotten through difficult moments before. Try some grounding techniques or deep breathing to help ease the anxiety.",
            
            'neutral': "You're reflecting on things in a balanced way. ☯️ This calm perspective can be helpful for processing experiences. "
                      "What insights are you gaining from reviewing your day?"
        }
        
        # Get base response
        base_response = responses.get(emotion, 
            "Thank you for journaling today. 💜 Your thoughts and feelings matter. Keep taking time to reflect on your experiences.")
        
        # Add supportive context based on risk level
        if risk_level == 'Critical Risk':
            base_response += "\n\nYour well-being is important. If you're struggling, please reach out to a mental health professional or crisis service."
        elif risk_level == 'High Risk':
            base_response += "\n\nIt sounds like you're going through a challenging time. Consider talking to someone you trust or a counselor."
        elif sentiment > 0.5:
            base_response += "\n\nKeep nurturing these positive feelings - they're a sign of your strength and resilience! 💪"
        
        return base_response


# Global analyzer instance
analyzer = EmotionAnalyzer()
