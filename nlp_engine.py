import re
import json
from typing import Dict, List, Tuple, Optional
from rapidfuzz import fuzz, process
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
import warnings
warnings.filterwarnings('ignore')

# Download required NLTK data (only once)
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)

class NLPEngine:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Intent keywords mapping with patterns
        self.intent_keywords = {
            'greeting': ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening', 'greetings'],
            'goodbye': ['bye', 'goodbye', 'see you', 'farewell', 'exit', 'quit'],
            'thanks': ['thank', 'thanks', 'appreciate', 'grateful', 'helpful'],
            'watering': ['water', 'watering', 'moisture', 'wet', 'dry', 'thirsty', 'hydrate', 'how often', 'frequency'],
            'sunlight': ['sun', 'sunlight', 'light', 'bright', 'shade', 'direct', 'indirect', 'window'],
            'soil': ['soil', 'dirt', 'potting', 'medium', 'compost', 'drainage'],
            'fertilizer': ['fertilizer', 'feed', 'nutrient', 'food', 'compost', 'manure'],
            'disease': ['disease', 'sick', 'ill', 'problem', 'issue', 'trouble'],
            'symptoms': ['yellow', 'brown', 'wilting', 'drooping', 'spots', 'mold', 'fungus', 'pests', 'aphids', 'turning', 'leaves'],
            'medicinal': ['medicine', 'medicinal', 'health', 'healing', 'treatment', 'cure', 'benefits', 'uses'],
            'propagation': ['propagate', 'cutting', 'seed', 'reproduce', 'multiply', 'grow', 'planting'],
            'beginner_plants': ['beginner', 'easy', 'simple', 'start', 'first', 'new', 'recommend', 'best'],
            'teach_fact': ['remember', 'learn', 'teach', 'tell you', 'inform', 'update', 'fact'],
            'care_general': ['care', 'take care', 'maintain', 'look after', 'how to']
        }
        
        # Plant names for fuzzy matching
        self.plant_names = [
            'aloe vera', 'tulsi', 'holy basil', 'neem', 'mint', 'turmeric', 
            'ginger', 'curry leaves', 'moringa'
        ]
        
        # Disease names for fuzzy matching
        self.disease_names = [
            'root rot', 'powdery mildew', 'leaf spot', 'aphids', 
            'yellow leaves', 'brown leaf tips'
        ]
        
        # Common spelling corrections
        self.spelling_corrections = {
            'aloe': 'aloe vera',
            'alvera': 'aloe vera',
            'tulsai': 'tulsi',
            'tulse': 'tulsi',
            'nim': 'neem',
            'mynth': 'mint',
            'tumeric': 'turmeric',
            'ginger': 'ginger',
            'curry leaf': 'curry leaves',
            'moringa': 'moringa',
            'waterng': 'watering',
            'watern': 'watering',
            'wter': 'water',
            'sunlite': 'sunlight',
            'lite': 'light',
            'soil': 'soil',
            'fertlizer': 'fertilizer',
            'fertliser': 'fertilizer',
            'desease': 'disease',
            'desiese': 'disease',
            'symtom': 'symptom',
            'syptom': 'symptom',
            'yelow': 'yellow',
            'yello': 'yellow',
            'brow': 'brown',
            'brwn': 'brown',
            'wiltng': 'wilting',
            'propagtion': 'propagation',
            'medicnal': 'medicinal'
        }
        
        # Response templates
        self.response_templates = {
            'greeting': [
                "Hello! 🌱 I'm PlantCare AI, your smart gardening assistant. How can I help you today?",
                "Hi there! 🌿 What plant questions can I help you with?",
                "Good day! 🪴 Ready to help with your plant care needs!"
            ],
            'goodbye': [
                "Goodbye! 🌱 Happy gardening!",
                "See you later! 🌿 Take care of your plants!",
                "Bye! 🪴 Feel free to come back anytime!"
            ],
            'thanks': [
                "You're welcome! 🌱 Happy to help!",
                "My pleasure! 🌿 Anything else you'd like to know?",
                "Glad I could help! 🪴 Keep those plants thriving!"
            ],
            'fallback': [
                "I'm not sure about that 🌱. Can you provide more details about the plant or issue?",
                "Hmm, I don't have information on that 🤔. Could you rephrase or give me more context?",
                "I'm still learning! 🌿 Could you tell me more about what you're looking for?"
            ]
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s]', ' ', text)  # Remove punctuation
        text = re.sub(r'\s+', ' ', text)  # Normalize whitespace
        return text
    
    def correct_spelling(self, text: str) -> str:
        """Apply common spelling corrections"""
        words = text.split()
        corrected_words = []
        
        for word in words:
            if word in self.spelling_corrections:
                corrected_words.append(self.spelling_corrections[word])
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)
    
    def tokenize_and_lemmatize(self, text: str) -> List[str]:
        """Tokenize and lemmatize text"""
        tokens = word_tokenize(text)
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                 if token not in self.stop_words and len(token) > 2]
        return tokens
    
    def detect_plant_name(self, text: str) -> Optional[str]:
        """Detect plant name using fuzzy matching"""
        # First try exact matching
        for plant in self.plant_names:
            if plant in text.lower():
                return plant
        
        # Then try fuzzy matching
        result = process.extractOne(text.lower(), self.plant_names, scorer=fuzz.partial_ratio)
        if result and result[1] > 70:  # Confidence threshold
            return result[0]
        
        return None
    
    def detect_disease_name(self, text: str) -> Optional[str]:
        """Detect disease name using fuzzy matching"""
        # First try exact matching
        for disease in self.disease_names:
            if disease in text.lower():
                return disease
        
        # Then try fuzzy matching
        result = process.extractOne(text.lower(), self.disease_names, scorer=fuzz.partial_ratio)
        if result and result[1] > 70:  # Confidence threshold
            return result[0]
        
        return None
    
    def detect_intent(self, text: str) -> Tuple[str, float]:
        """Detect intent with improved pattern matching"""
        text = text.lower()
        
        # Pattern-based detection for better accuracy
        patterns = {
            'symptoms': [
                r'why are.*leaves.*turning',
                r'leaves.*turning.*yellow',
                r'leaves.*turning.*brown',
                r'plant.*leaves.*yellow',
                r'plant.*leaves.*brown',
                r'wilting.*plant',
                r'drooping.*plant',
                r'spots.*leaves'
            ],
            'medicinal': [
                r'medicinal.*uses',
                r'uses.*of.*',
                r'benefits.*of.*',
                r'health.*benefits',
                r'healing.*properties'
            ],
            'watering': [
                r'how often.*water',
                r'water.*frequency',
                r'when.*water',
                r'water.*schedule'
            ],
            'beginner_plants': [
                r'best.*plants.*beginner',
                r'easy.*plants',
                r'plants.*beginner',
                r'good.*plants.*start',
                r'recommend.*plants'
            ],
            'teach_fact': [
                r'teach.*bot',
                r'teach.*new.*fact',
                r'learn.*new.*fact'
            ]
        }
        
        # Check pattern matches first
        for intent, pattern_list in patterns.items():
            for pattern in pattern_list:
                if re.search(pattern, text):
                    return intent, 0.9
        
        # Fallback to keyword matching
        intent_scores = {}
        
        # Check each intent's keywords
        for intent, keywords in self.intent_keywords.items():
            score = 0
            matched_keywords = 0
            
            for keyword in keywords:
                if keyword in text:
                    # Weight by keyword length and exactness
                    if len(keyword.split()) > 1:
                        score += 2  # Multi-word phrases get higher weight
                    else:
                        score += 1
                    matched_keywords += 1
            
            # Bonus for multiple keyword matches
            if matched_keywords > 1:
                score += matched_keywords * 0.5
            
            # Normalize score
            intent_scores[intent] = score / len(keywords) if keywords else 0
        
        # Get the intent with highest score
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            confidence = min(intent_scores[best_intent], 1.0)
            
            # Lower confidence threshold for better detection
            if confidence < 0.15:
                return 'fallback', 0.0
            
            return best_intent, confidence
        
        return 'fallback', 0.0
    
    def detect_sentiment(self, text: str) -> str:
        """Simple sentiment detection"""
        positive_words = ['good', 'great', 'excellent', 'happy', 'love', 'perfect', 'healthy']
        negative_words = ['bad', 'sad', 'worried', 'concerned', 'problem', 'issue', 'dying', 'dead']
        
        text_lower = text.lower()
        positive_score = sum(1 for word in positive_words if word in text_lower)
        negative_score = sum(1 for word in negative_words if word in text_lower)
        
        if positive_score > negative_score:
            return 'positive'
        elif negative_score > positive_score:
            return 'negative'
        else:
            return 'neutral'
    
    def extract_entities(self, text: str) -> Dict[str, str]:
        """Extract entities from text with improved patterns"""
        entities = {}
        text_lower = text.lower()
        
        # Detect plant name with improved patterns
        plant = self.detect_plant_name(text)
        if plant:
            entities['plant'] = plant
        
        # Detect disease name
        disease = self.detect_disease_name(text)
        if disease:
            entities['disease'] = disease
        
        # Extract care topics with better context
        care_topics = {
            'water': any(word in text_lower for word in ['water', 'watering', 'moisture', 'wet', 'dry', 'thirsty', 'how often', 'frequency']),
            'sunlight': any(word in text_lower for word in ['sun', 'sunlight', 'light', 'bright', 'shade', 'direct', 'indirect']),
            'soil': any(word in text_lower for word in ['soil', 'dirt', 'potting', 'medium', 'compost', 'drainage']),
            'fertilizer': any(word in text_lower for word in ['fertilizer', 'feed', 'nutrient', 'food', 'manure'])
        }
        
        entities['care_topics'] = [topic for topic, present in care_topics.items() if present]
        
        # Extract specific patterns for better understanding
        if 'how often' in text_lower or 'frequency' in text_lower:
            entities['question_type'] = 'frequency'
        elif 'why' in text_lower:
            entities['question_type'] = 'why'
        elif 'what' in text_lower:
            entities['question_type'] = 'what'
        elif 'best' in text_lower:
            entities['question_type'] = 'recommendation'
        
        return entities
    
    def process_message(self, message: str) -> Dict:
        """Main processing pipeline"""
        # Clean and preprocess
        cleaned = self.clean_text(message)
        corrected = self.correct_spelling(cleaned)
        tokens = self.tokenize_and_lemmatize(corrected)
        
        # Extract information
        intent, confidence = self.detect_intent(corrected)
        sentiment = self.detect_sentiment(message)
        entities = self.extract_entities(corrected)
        
        return {
            'original': message,
            'cleaned': cleaned,
            'corrected': corrected,
            'tokens': tokens,
            'intent': intent,
            'confidence': confidence,
            'sentiment': sentiment,
            'entities': entities
        }
    
    def get_response_template(self, intent: str, sentiment: str = 'neutral') -> str:
        """Get appropriate response template"""
        if intent in self.response_templates:
            templates = self.response_templates[intent]
            return templates[hash(message) % len(templates)]  # Simple rotation
        else:
            templates = self.response_templates['fallback']
            return templates[0]
    
    def generate_follow_up_question(self, intent: str, entities: Dict) -> str:
        """Generate contextual follow-up questions"""
        if intent == 'disease' and 'plant' not in entities:
            return "Which plant are you asking about? 🌱"
        
        if intent == 'symptoms' and 'plant' not in entities:
            return "What plant are you having issues with? 🤔"
        
        if intent == 'watering' and 'plant' not in entities:
            return "Which plant would you like to know about watering for? 💧"
        
        if intent == 'medicinal' and 'plant' not in entities:
            return "Which medicinal plant are you interested in? 🌿"
        
        return None
    
    def calculate_response_confidence(self, nlp_result: Dict, db_result: any = None) -> float:
        """Calculate overall confidence for the response"""
        base_confidence = nlp_result['confidence']
        
        # Boost confidence if we found entities
        if nlp_result['entities']:
            base_confidence += 0.2
        
        # Boost confidence if we have database results
        if db_result:
            base_confidence += 0.3
        
        return min(base_confidence, 1.0)
