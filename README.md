# PlantCare AI: Smart Gardening and Medicinal Plant Assistant Chatbot

An advanced web-based chatbot that helps users with plant care, disease identification, and medicinal plant information using Natural Language Processing and machine learning.

## 🌱 Features

### Core Functionality
- **Natural Language Processing**: Advanced text processing with tokenization, lemmatization, and fuzzy matching
- **Intent Detection**: Understands user intents like watering, sunlight, diseases, medicinal uses, etc.
- **Spelling Correction**: Handles common spelling mistakes in plant names and terminology
- **Self-Learning**: Learns new facts from users and stores them for future reference
- **Three-Tier Architecture**: Clean separation of interface, inference engine, and database

### Chat Interface
- **Modern UI**: Beautiful, responsive chat interface with emoji support
- **Voice Input**: Optional voice recognition using Web Speech API
- **Quick Suggestions**: Clickable suggested questions for easy navigation
- **Real-time Responses**: Fast, context-aware responses with typing indicators
- **Chat History**: Saves conversation history for reference

### Plant Knowledge Base
- **8 Medicinal Plants**: Aloe Vera, Tulsi, Neem, Mint, Turmeric, Ginger, Curry Leaves, Moringa
- **6 Common Diseases**: Root Rot, Powdery Mildew, Leaf Spot, Aphids, Yellow Leaves, Brown Tips
- **Care Information**: Watering, sunlight, soil, fertilizer, propagation guidance
- **Medicinal Uses**: Traditional uses with safety disclaimers

## 🏗️ Architecture

### 1. Natural Language Interface (Frontend)
- **HTML5/CSS3/JavaScript**: Modern web technologies
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Interactive Elements**: Emoji picker, voice input, suggestion buttons
- **Real-time Communication**: AJAX-based chat with Flask backend

### 2. Inference Engine (Backend)
- **Python/Flask**: RESTful API server
- **NLP Pipeline**: 
  - Text cleaning and preprocessing
  - Spelling correction using fuzzy matching
  - Intent detection with confidence scoring
  - Entity extraction (plants, diseases, care topics)
  - Sentiment analysis
  - Contextual response generation

### 3. Database/Knowledge Base
- **SQLite Database**: Lightweight, file-based database
- **7 Tables**: plants, plant_care, diseases, medicinal_uses, faqs, user_learned_facts, chat_history
- **Seeded Data**: Comprehensive initial plant and disease information
- **Dynamic Learning**: Stores user-taught facts for future use

## 🚀 Installation and Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Step 1: Clone/Download the Project
```bash
# If using git (optional)
git clone <repository-url>
cd PlantCare-AI

# Or simply download and extract the project folder
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv plantcare_env

# Activate virtual environment
# Windows:
plantcare_env\Scripts\activate
# macOS/Linux:
source plantcare_env/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python app.py
```

### Step 5: Access the Chatbot
Open your web browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
PlantCare AI/
├── app.py                 # Flask backend application
├── database.py            # Database management and seeding
├── nlp_engine.py          # NLP processing engine
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── plantcare.db          # SQLite database (auto-generated)
├── templates/
│   └── index.html        # Main chat interface
└── static/
    ├── style.css         # Modern CSS styling
    └── script.js         # Frontend JavaScript
```

## 🧠 NLP Features

### Text Processing Pipeline
1. **Text Cleaning**: Removes punctuation, normalizes whitespace
2. **Spelling Correction**: Fixes common misspellings using fuzzy matching
3. **Tokenization**: Splits text into individual words
4. **Lemmatization**: Reduces words to base forms
5. **Stop Word Removal**: Removes common words (the, is, at, etc.)

### Intent Detection
- **Keyword Matching**: Uses predefined keyword sets for each intent
- **Fuzzy Matching**: Handles variations and misspellings
- **Confidence Scoring**: Provides confidence levels for predictions
- **Context Awareness**: Considers conversation context

### Supported Intents
- `greeting` - Hello, hi, good morning
- `goodbye` - Bye, see you, farewell
- `thanks` - Thank you, appreciate
- `watering` - Water, moisture, hydration
- `sunlight` - Sun, light, shade requirements
- `soil` - Soil type, potting, drainage
- `fertilizer` - Feeding, nutrients
- `disease` - Plant diseases and problems
- `symptoms` - Yellow leaves, wilting, spots
- `medicinal` - Medicinal uses and benefits
- `propagation` - Growing new plants
- `beginner_plants` - Easy plants for starters
- `teach_fact` - Learning from users

## 🌿 Plant Knowledge

### Available Plants
1. **Aloe Vera** - Succulent with skin healing properties
2. **Tulsi (Holy Basil)** - Sacred herb with medicinal uses
3. **Neem** - Tree with antibacterial properties
4. **Mint** - Aromatic herb for digestion
5. **Turmeric** - Anti-inflammatory rhizome
6. **Ginger** - Spicy rhizome for nausea
7. **Curry Leaves** - Aromatic cooking herb
8. **Moringa** - Nutrient-dense superfood tree

### Disease Information
- **Root Rot** - Overwatering, poor drainage
- **Powdery Mildew** - Fungal infection
- **Leaf Spot** - Fungal/bacterial spots
- **Aphids** - Common pest problem
- **Yellow Leaves** - Multiple possible causes
- **Brown Leaf Tips** - Environmental stress

## 🔧 API Endpoints

### Chat Endpoint
```http
POST /chat
Content-Type: application/json

{
  "message": "How often should I water aloe vera?"
}

Response:
{
  "reply": "Water your aloe vera once every 2-3 weeks...",
  "intent": "watering",
  "confidence": 0.87,
  "emoji": "💧",
  "suggestions": ["What about sunlight for aloe vera?"]
}
```

### Learn Fact Endpoint
```http
POST /learn
Content-Type: application/json

{
  "fact": "Remember that curry leaves need full sunlight"
}

Response:
{
  "success": true,
  "message": "Thank you! I've learned that about curry leaves 🌱",
  "plant": "curry leaves",
  "topic": "sunlight"
}
```

### Other Endpoints
- `GET /suggestions` - Get suggested questions
- `GET /history` - Get chat history
- `GET /learned_facts` - Get user-taught facts

## 🎯 Example Interactions

### Basic Plant Care
```
User: How often should I water aloe vera?
Bot: 💧 **Watering:** Once every 2-3 weeks, allow soil to dry completely between waterings. Overwatering is the most common cause of problems.
```

### Disease Help
```
User: My plant leaves are turning yellow
Bot: 🍂 **Yellow leaves** can be caused by:
• Overwatering (most common)
• Underwatering  
• Nutrient deficiency
• Insufficient light

Check your soil moisture - is it wet or dry? 🤔
```

### Medicinal Information
```
User: What are the medicinal uses of tulsi?
Bot: 💊 **Medicinal Uses:** Traditionally used for cough, cold, stress relief, and immunity support
⚠️ **Warning:** This is general information only, not medical advice.
```

### Learning Feature
```
User: Remember that mint grows well in partial shade
Bot: Thank you! I've learned that about mint 🌱

User: What kind of light does mint need?
Bot: 💧 **Watering:** Frequent watering, keep soil moist
☀️ **Sunlight:** Partial sunlight
🧠 **Learned:** Remember that mint grows well in partial shade
```

## 🔍 Advanced Features

### Fuzzy Matching
The chatbot understands misspelled words:
- "alo vera waterng" → "aloe vera watering"
- "y leaves trning yelow" → "yellow leaves turning"

### Contextual Responses
The bot provides follow-up questions when information is incomplete:
- If disease mentioned but no plant → "Which plant are you asking about?"
- If symptoms mentioned but no plant → "What plant are you having issues with?"

### Confidence Scoring
Each response includes a confidence score (0.0-1.0) indicating how certain the bot is about the answer.

## 🛠️ Customization

### Adding New Plants
1. Add plant data to `database.py` in the `seed_database()` method
2. Update plant names in `nlp_engine.py` for fuzzy matching
3. Restart the application

### Adding New Intents
1. Add intent keywords to `nlp_engine.py`
2. Create response handler in `app.py`
3. Update frontend suggestions if needed

### Extending NLP
- Add more spelling corrections
- Implement TF-IDF for better intent classification
- Add sentiment analysis for emotional responses
- Implement context memory for multi-turn conversations

## 🔒 Safety and Disclaimers

### Medical Information
All medicinal plant information includes safety disclaimers:
- "This is general information only, not medical advice"
- "Consult healthcare provider before medicinal use"

### Data Privacy
- No personal data is collected
- Chat history is stored locally only
- No external API calls for data processing

## 🐛 Troubleshooting

### Common Issues

#### Database Not Found
```bash
# The database is created automatically when you first run app.py
# If you get database errors, delete plantcare.db and restart
```

#### NLTK Data Missing
```bash
# The NLP engine downloads required NLTK data automatically
# If you get NLTK errors, run:
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
```

#### Voice Recognition Not Working
- Voice recognition only works in Chrome/Edge browsers
- Microphone permission must be granted
- HTTPS connection may be required for some browsers

#### Port Already in Use
```bash
# Change port in app.py:
app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
```

## 🎨 Design Features

### Visual Elements
- **Green Theme**: Nature-inspired color palette
- **Emoji Support**: Contextual emojis for better engagement
- **Responsive Design**: Works on all screen sizes
- **Animations**: Smooth transitions and micro-interactions
- **Accessibility**: ARIA labels, keyboard navigation

### User Experience
- **Typing Indicators**: Shows when bot is "thinking"
- **Quick Suggestions**: One-click question templates
- **Voice Input**: Hands-free interaction option
- **Chat History**: Reference previous conversations
- **Clear Visual Hierarchy**: Easy to read and navigate

## 📈 Performance

### Optimization Features
- **Efficient NLP**: Optimized text processing pipeline
- **Database Indexing**: Fast query responses
- **Caching**: Common responses cached for speed
- **Lazy Loading**: Resources loaded as needed
- **Minimal Dependencies**: Lightweight, focused stack

### Scalability Considerations
- **Modular Architecture**: Easy to extend and maintain
- **Database Abstraction**: Can switch to PostgreSQL/MySQL
- **API Design**: RESTful endpoints for integration
- **Error Handling**: Robust error recovery

## 🤝 Contributing

### Development Guidelines
1. Follow PEP 8 for Python code
2. Use semantic HTML5 markup
3. Implement responsive CSS with mobile-first approach
4. Add comprehensive error handling
5. Include unit tests for new features

### Testing
```bash
# Test the application manually:
1. Start the server: python app.py
2. Open browser to http://localhost:5000
3. Test various question types
4. Verify learning functionality
5. Check responsive design on mobile
```

## 📄 License

This project is created for educational purposes. Feel free to use, modify, and distribute for learning and development.

## 🙏 Acknowledgments

- **NLTK**: Natural Language Processing toolkit
- **RapidFuzz**: Fast fuzzy string matching
- **Flask**: Lightweight web framework
- **Font Awesome**: Icon library
- **Google Fonts**: Inter font family

---

## 🌟 Quick Start Summary

1. **Install**: `pip install -r requirements.txt`
2. **Run**: `python app.py`
3. **Open**: `http://localhost:5000`
4. **Chat**: Ask about plant care, diseases, or medicinal plants!
5. **Teach**: Use "Remember that..." to teach the bot new facts

Enjoy your smart gardening assistant! 🌱🌿🪴
