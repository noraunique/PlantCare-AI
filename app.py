from flask import Flask, render_template, request, jsonify, session
from database import Database
from nlp_engine import NLPEngine
import json
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'plantcare_ai_secret_key_2024'

# Initialize components
db = Database()
nlp = NLPEngine()

@app.route('/')
def index():
    """Main chatbot interface"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Process user message and return bot response"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'reply': "Please type a message! 🌱",
                'intent': 'fallback',
                'confidence': 0.0,
                'emoji': '🤔',
                'suggestions': get_suggestions()
            })
        
        # Process message with NLP
        nlp_result = nlp.process_message(user_message)
        intent = nlp_result['intent']
        confidence = nlp_result['confidence']
        entities = nlp_result['entities']
        
        # Generate response based on intent
        response_data = generate_response(nlp_result)
        
        # Save chat history
        db.save_chat_history(
            user_message, 
            response_data['reply'], 
            intent
        )
        
        return jsonify(response_data)
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        return jsonify({
            'reply': "I'm having some technical difficulties 🌱. Please try again!",
            'intent': 'error',
            'confidence': 0.0,
            'emoji': '⚠️',
            'suggestions': get_suggestions()
        })

@app.route('/learn', methods=['POST'])
def learn_fact():
    """Learn new fact from user"""
    try:
        data = request.get_json()
        fact_text = data.get('fact', '').strip()
        
        if not fact_text:
            return jsonify({
                'success': False,
                'message': 'Please provide a fact to learn! 🌱'
            })
        
        # Process the fact to extract plant and topic
        nlp_result = nlp.process_message(fact_text)
        entities = nlp_result['entities']
        
        # Try to extract plant name
        plant_name = entities.get('plant', 'unknown plant')
        
        # Determine topic based on content
        topic = 'general'
        if 'water' in fact_text.lower():
            topic = 'watering'
        elif 'sun' in fact_text.lower() or 'light' in fact_text.lower():
            topic = 'sunlight'
        elif 'soil' in fact_text.lower():
            topic = 'soil'
        elif 'fertil' in fact_text.lower():
            topic = 'fertilizer'
        elif 'medicin' in fact_text.lower() or 'health' in fact_text.lower():
            topic = 'medicinal'
        
        # Save the learned fact
        db.save_learned_fact(plant_name, topic, fact_text)
        
        return jsonify({
            'success': True,
            'message': f'Thank you! I\'ve learned that about {plant_name} 🌱',
            'plant': plant_name,
            'topic': topic
        })
        
    except Exception as e:
        print(f"Error in learn endpoint: {e}")
        return jsonify({
            'success': False,
            'message': 'I had trouble learning that fact. Please try again! 🤔'
        })

@app.route('/suggestions')
def get_suggestions():
    """Get suggested questions"""
    suggestions = [
        "How often should I water aloe vera?",
        "Why are my plant leaves turning yellow?",
        "Medicinal uses of tulsi",
        "Best plants for beginners",
        "What is powdery mildew?",
        "Teach the bot a new plant fact",
        "How to propagate mint?",
        "Sunlight requirements for neem?",
        "Soil for curry leaves?",
        "Fertilizer for moringa?"
    ]
    return jsonify(suggestions)

@app.route('/history')
def get_history():
    """Get recent chat history"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT user_message, bot_response, detected_intent, created_at 
            FROM chat_history 
            ORDER BY created_at DESC 
            LIMIT 20
        ''')
        
        history = []
        for row in cursor.fetchall():
            history.append({
                'user_message': row[0],
                'bot_response': row[1],
                'intent': row[2],
                'timestamp': row[3]
            })
        
        conn.close()
        return jsonify(history)
        
    except Exception as e:
        print(f"Error in history endpoint: {e}")
        return jsonify([])

@app.route('/learned_facts')
def get_learned_facts():
    """Get all learned facts"""
    try:
        facts = db.get_learned_facts()
        fact_list = []
        
        for fact in facts:
            fact_list.append({
                'plant': fact[0],
                'topic': fact[1],
                'fact': fact[2]
            })
        
        return jsonify(fact_list)
        
    except Exception as e:
        print(f"Error in learned_facts endpoint: {e}")
        return jsonify([])

def generate_response(nlp_result):
    """Generate appropriate response based on NLP analysis"""
    intent = nlp_result['intent']
    confidence = nlp_result['confidence']
    entities = nlp_result['entities']
    sentiment = nlp_result['sentiment']
    
    # First check if we have a direct FAQ match
    original_message = nlp_result['original']
    faq_match = db.get_faq_by_question(original_message)
    
    if faq_match:
        return {
            'reply': faq_match[1],  # Use the exact answer from database
            'intent': intent,
            'confidence': 1.0,  # High confidence for FAQ matches
            'emoji': '🌱',
            'suggestions': get_suggestions().json
        }
    
    # Handle different intents
    if intent == 'greeting':
        return {
            'reply': nlp.response_templates['greeting'][random.randint(0, 2)],
            'intent': intent,
            'confidence': confidence,
            'emoji': '😊',
            'suggestions': get_suggestions().json
        }
    
    elif intent == 'goodbye':
        return {
            'reply': nlp.response_templates['goodbye'][random.randint(0, 2)],
            'intent': intent,
            'confidence': confidence,
            'emoji': '👋',
            'suggestions': []
        }
    
    elif intent == 'thanks':
        return {
            'reply': nlp.response_templates['thanks'][random.randint(0, 2)],
            'intent': intent,
            'confidence': confidence,
            'emoji': '🌱',
            'suggestions': get_suggestions().json
        }
    
    elif intent == 'teach_fact':
        return {
            'reply': 'Sure 🌱 Tell me a fact like: Remember that curry leaves need full sunlight.',
            'intent': 'teach_fact',
            'confidence': confidence,
            'emoji': '🧠',
            'suggestions': []
        }
    
    # Handle symptom queries first (most specific)
    elif intent == 'symptoms':
        return handle_symptom_query(nlp_result)
    
    # Handle medicinal queries
    elif intent == 'medicinal':
        return handle_medicinal_query(nlp_result)
    
    # Handle beginner plants
    elif intent == 'beginner_plants':
        return handle_beginner_query(nlp_result)
    
    # Handle plant-specific queries
    elif entities.get('plant'):
        return handle_plant_query(nlp_result)
    
    # Handle disease queries
    elif entities.get('disease'):
        return handle_disease_query(nlp_result)
    
    # Handle general care queries
    elif intent in ['watering', 'sunlight', 'soil', 'fertilizer']:
        return handle_care_query(nlp_result)
    
    # Fallback response
    else:
        follow_up = nlp.generate_follow_up_question(intent, entities)
        if follow_up:
            return {
                'reply': follow_up,
                'intent': intent,
                'confidence': confidence,
                'emoji': '🤔',
                'suggestions': get_suggestions().json
            }
        
        return {
            'reply': nlp.response_templates['fallback'][0],
            'intent': 'fallback',
            'confidence': 0.0,
            'emoji': '🌱',
            'suggestions': get_suggestions().json
        }

def handle_plant_query(nlp_result):
    """Handle queries about specific plants"""
    plant_name = nlp_result['entities']['plant']
    intent = nlp_result['intent']
    
    # Check learned facts first
    learned_facts = db.get_learned_facts(plant_name)
    
    # Get plant data from database
    plant_data = db.get_plant_by_name(plant_name)
    
    if not plant_data:
        return {
            'reply': f"I don't have information about {plant_name} yet. 🌱 Would you like to teach me about it?",
            'intent': 'unknown_plant',
            'confidence': 0.0,
            'emoji': '🤔',
            'suggestions': ["Teach the bot a new plant fact"]
        }
    
    # Extract plant information
    response_parts = []
    
    if intent == 'watering' or 'water' in nlp_result['entities'].get('care_topics', []):
        if plant_data[5]:  # watering info
            # Provide specific response for aloe vera watering frequency
            if plant_name.lower() == 'aloe vera':
                response_parts.append("Aloe vera should be watered once every 2–3 weeks. Let soil dry completely before watering again. 💧")
            else:
                response_parts.append(f"💧 **Watering:** {plant_data[5]}")
    
    if intent == 'sunlight' or 'sunlight' in nlp_result['entities'].get('care_topics', []):
        if plant_data[6]:  # sunlight info
            response_parts.append(f"☀️ **Sunlight:** {plant_data[6]}")
    
    if intent == 'soil' or 'soil' in nlp_result['entities'].get('care_topics', []):
        if plant_data[7]:  # soil info
            response_parts.append(f"🌱 **Soil:** {plant_data[7]}")
    
    if intent == 'fertilizer' or 'fertilizer' in nlp_result['entities'].get('care_topics', []):
        if plant_data[8]:  # fertilizer info
            response_parts.append(f"🌿 **Fertilizer:** {plant_data[8]}")
    
    if intent == 'medicinal':
        if plant_data[11]:  # medicinal uses
            response_parts.append(f"💊 **Medicinal Uses:** {plant_data[11]}")
            if plant_data[12]:  # warning
                response_parts.append(f"⚠️ **Warning:** {plant_data[12]}")
    
    # If no specific intent, give general care info
    if not response_parts:
        response_parts.append(f"🌿 **{plant_data[1]}** ({plant_data[2]})")
        if plant_data[5]:
            response_parts.append(f"💧 **Watering:** {plant_data[5]}")
        if plant_data[6]:
            response_parts.append(f"☀️ **Sunlight:** {plant_data[6]}")
        if plant_data[9]:  # common tips
            response_parts.append(f"💡 **Tips:** {plant_data[9]}")
    
    # Add learned facts if any
    for fact in learned_facts:
        if intent in fact[1].lower() or not intent:
            response_parts.append(f"🧠 **Learned:** {fact[2]}")
    
    response = '\n\n'.join(response_parts)
    
    return {
        'reply': response,
        'intent': intent,
        'confidence': nlp_result['confidence'],
        'emoji': '🌱',
        'suggestions': get_suggestions().json
    }

def handle_disease_query(nlp_result):
    """Handle queries about plant diseases"""
    disease_name = nlp_result['entities']['disease']
    disease_data = db.get_disease_by_name(disease_name)
    
    if not disease_data:
        return {
            'reply': f"I don't have information about {disease_name} yet. 🌱",
            'intent': 'unknown_disease',
            'confidence': 0.0,
            'emoji': '🤔',
            'suggestions': get_suggestions().json
        }
    
    response = f"🦠 **{disease_data[1]}**\n\n"
    response += f"🔍 **Symptoms:** {disease_data[2]}\n\n"
    response += f"⚠️ **Causes:** {disease_data[3]}\n\n"
    response += f"💊 **Treatment:** {disease_data[4]}"
    
    return {
        'reply': response,
        'intent': 'disease',
        'confidence': nlp_result['confidence'],
        'emoji': '🦠',
        'suggestions': get_suggestions().json
    }

def handle_care_query(nlp_result):
    """Handle general care queries without specific plant"""
    intent = nlp_result['intent']
    care_info = {
        'watering': '💧 Most plants need water when the top inch of soil feels dry. Succulents need less, tropical plants need more.',
        'sunlight': '☀️ Most houseplants prefer bright indirect light. Check your plant\'s specific needs for best results.',
        'soil': '🌱 Well-draining soil is crucial for most plants. Add perlite or sand for better drainage.',
        'fertilizer': '🌿 Feed plants during growing season (spring/summer) with balanced fertilizer. Reduce in winter.'
    }
    
    response = care_info.get(intent, '🌱 What specific aspect of plant care would you like to know about?')
    response += '\n\nWhich plant are you asking about? 🤔'
    
    return {
        'reply': response,
        'intent': intent,
        'confidence': nlp_result['confidence'],
        'emoji': '🌱',
        'suggestions': get_suggestions().json
    }

def handle_medicinal_query(nlp_result):
    """Handle medicinal plant queries"""
    plant_name = nlp_result['entities'].get('plant')
    
    if not plant_name:
        return {
            'reply': '🌿 Which medicinal plant are you interested in? I can help with aloe vera, tulsi, neem, mint, turmeric, ginger, curry leaves, or moringa.',
            'intent': 'medicinal',
            'confidence': nlp_result['confidence'],
            'emoji': '🌿',
            'suggestions': ['Medicinal uses of tulsi', 'Medicinal uses of aloe vera', 'Medicinal uses of neem']
        }
    
    # Get medicinal data for specific plant
    plant_data = db.get_plant_by_name(plant_name)
    if plant_data and plant_data[11]:  # medicinal uses
        response = f"Tulsi is traditionally used for cough, cold, stress relief, and immunity support. 💊\nNote: This is general information, not medical advice."
        if plant_name.lower() == 'tulsi':
            response = f"Tulsi is traditionally used for cough, cold, stress relief, and immunity support. 💊\nNote: This is general information, not medical advice."
        elif plant_name.lower() == 'aloe vera':
            response = f"Aloe vera is traditionally used for soothing minor burns and skin irritation. 💊\nNote: This is general information, not medical advice."
        else:
            response = f"{plant_name} has various traditional medicinal uses. {plant_data[11]} 💊\nNote: This is general information, not medical advice."
        
        return {
            'reply': response,
            'intent': 'medicinal',
            'confidence': nlp_result['confidence'],
            'emoji': '💊',
            'suggestions': ['Medicinal uses of tulsi', 'Medicinal uses of aloe vera', 'Medicinal uses of neem']
        }
    
    # Fallback to plant query handler
    nlp_result['intent'] = 'medicinal'
    return handle_plant_query(nlp_result)

def handle_beginner_query(nlp_result):
    """Handle beginner plant recommendations"""
    beginner_plants = [
        '🌱 **Aloe Vera** - Very low maintenance, needs minimal water',
        '🌿 **Tulsi** - Easy to grow, medicinal and hardy',
        '🌵 **Mint** - Grows fast, forgiving and useful',
        '🪴 **Curry Leaves** - Hardy plant, great for cooking',
        '🌾 **Moringa** - Drought tolerant and nutrient-rich',
        '� **Snake Plant** - Tolerates low light and infrequent watering'
    ]
    
    response = '🌱 **Best Plants for Beginners:**\n\n' + '\n\n'.join(beginner_plants)
    response += '\n\nThese plants are very forgiving and perfect for learning plant care! 🌿'
    
    return {
        'reply': response,
        'intent': 'beginner_plants',
        'confidence': nlp_result['confidence'],
        'emoji': '🌱',
        'suggestions': ['How often should I water aloe vera?', 'Medicinal uses of tulsi?', 'How to grow mint?']
    }

def handle_symptom_query(nlp_result):
    """Handle symptom-based queries"""
    symptoms = nlp_result['corrected']
    
    # Common symptom patterns
    if 'yellow' in symptoms:
        return {
            'reply': 'Yellow leaves can happen because of overwatering, underwatering, low sunlight, or nutrient deficiency. 🌱\nIs the soil wet or dry? Also, what plant is it?',
            'intent': 'symptoms',
            'confidence': nlp_result['confidence'],
            'emoji': '🍂',
            'suggestions': ['Why are my plant leaves turning yellow?', 'How to fix overwatering?']
        }
    
    elif 'brown' in symptoms and ('tip' in symptoms or 'edge' in symptoms):
        return {
            'reply': '🍂 **Brown leaf tips** usually indicate:\n\n• Underwatering\n• Low humidity\n• Fertilizer burn\n• Salt buildup\n\nTry increasing humidity or adjusting your watering schedule! 💧',
            'intent': 'symptoms',
            'confidence': nlp_result['confidence'],
            'emoji': '🍂',
            'suggestions': ['How to increase humidity for plants?', 'Signs of overwatering vs underwatering']
        }
    
    elif 'wilt' in symptoms:
        return {
            'reply': '🥀 **Wilting** can mean:\n\n• Underwatering (soil is dry)\n• Overwatering (root rot)\n• Transplant shock\n• Heat stress\n\nCheck the soil moisture first - is it dry or soggy? 🤔',
            'intent': 'symptoms',
            'confidence': nlp_result['confidence'],
            'emoji': '🥀',
            'suggestions': ['How to check soil moisture?', 'Signs of root rot']
        }
    
    else:
        return {
            'reply': '🔍 I can help with symptoms like yellow leaves, brown tips, wilting, or pest issues. What specific symptoms are you seeing? Which plant is affected?',
            'intent': 'symptoms',
            'confidence': nlp_result['confidence'],
            'emoji': '🔍',
            'suggestions': ['Yellow leaves', 'Brown leaf tips', 'Wilting plants', 'Pest problems']
        }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
