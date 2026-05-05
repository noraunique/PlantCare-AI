import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_path="plantcare.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create plants table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                scientific_name TEXT,
                category TEXT,
                description TEXT
            )
        ''')
        
        # Create plant_care table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plant_care (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plant_id INTEGER,
                watering TEXT,
                sunlight TEXT,
                soil TEXT,
                fertilizer TEXT,
                propagation TEXT,
                common_tips TEXT,
                FOREIGN KEY (plant_id) REFERENCES plants (id)
            )
        ''')
        
        # Create diseases table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS diseases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                symptoms TEXT,
                causes TEXT,
                treatment TEXT
            )
        ''')
        
        # Create medicinal_uses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medicinal_uses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plant_id INTEGER,
                uses TEXT,
                warning TEXT,
                FOREIGN KEY (plant_id) REFERENCES plants (id)
            )
        ''')
        
        # Create faqs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS faqs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT,
                answer TEXT,
                intent TEXT,
                keywords TEXT
            )
        ''')
        
        # Create user_learned_facts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_learned_facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plant_name TEXT,
                topic TEXT,
                fact TEXT,
                created_at TEXT
            )
        ''')
        
        # Create chat_history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT,
                bot_response TEXT,
                detected_intent TEXT,
                created_at TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        self.seed_database()
    
    def seed_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Seed plants
        plants_data = [
            ("Aloe Vera", "Aloe barbadensis miller", "Succulent", "A popular succulent known for its medicinal properties"),
            ("Tulsi", "Ocimum sanctum", "Herb", "Holy basil, sacred plant in Hinduism with medicinal uses"),
            ("Neem", "Azadirachta indica", "Tree", "Known for its medicinal and pest-repellent properties"),
            ("Mint", "Mentha", "Herb", "Aromatic herb with digestive benefits"),
            ("Turmeric", "Curcuma longa", "Rhizome", "Golden spice with anti-inflammatory properties"),
            ("Ginger", "Zingiber officinale", "Rhizome", "Spicy rhizome used for digestion and nausea"),
            ("Curry Leaves", "Murraya koenigii", "Tree", "Aromatic leaves used in Indian cooking"),
            ("Moringa", "Moringa oleifera", "Tree", "Nutrient-dense tree known as drumstick tree")
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO plants (name, scientific_name, category, description) 
            VALUES (?, ?, ?, ?)
        ''', plants_data)
        
        # Seed plant care data
        plant_care_data = [
            (1, "Once every 2-3 weeks, allow soil to dry completely", "Bright indirect sunlight", "Sandy well-draining soil", "Light fertilizer in spring/summer", "Offsets/pups", "Perfect for beginners, very low maintenance"),
            (2, "Keep soil slightly moist but not soggy", "4-6 hours direct sunlight", "Well-draining fertile soil", "Monthly during growing season", "Seeds/cuttings", "Considered sacred, often grown in courtyards"),
            (3, "Moderate watering when soil is dry", "Full sunlight", "Well-draining soil", "Not heavy feeder", "Seeds/cuttings", "Natural pesticide, neem oil is very effective"),
            (4, "Frequent watering, keep soil moist", "Partial sunlight", "Rich moist soil", "Monthly feeding", "Cuttings/runners", "Grows very fast, can be invasive"),
            (5, "Regular moisture, don't let dry out", "Partial sunlight", "Rich loose soil", "Organic compost", "Rhizome division", "Needs warm climate, 8+ months growing season"),
            (6, "Moist soil but not waterlogged", "Partial shade", "Rich loose soil", "Organic matter", "Rhizome pieces", "Best grown in containers in most climates"),
            (7, "Moderate watering", "Full sunlight", "Well-draining soil", "Light feeding", "Seeds/cuttings", "Needs warm weather, sensitive to frost"),
            (8, "Low to moderate watering", "Full sunlight", "Well-draining soil", "Not required", "Seeds/cuttings", "Drought tolerant once established")
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO plant_care (plant_id, watering, sunlight, soil, fertilizer, propagation, common_tips) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', plant_care_data)
        
        # Seed medicinal uses
        medicinal_data = [
            (1, "Soothing minor burns and skin irritation, wound healing", "Do not consume without proper guidance"),
            (2, "Traditionally used for cough, cold, stress relief, and immunity support", "This is general information only, not medical advice"),
            (3, "Traditional antibacterial and skin-care uses, blood purification", "Consult healthcare provider before medicinal use"),
            (4, "Digestion support, freshness, headache relief, nausea", "Generally safe in culinary amounts"),
            (5, "Anti-inflammatory, joint pain, antioxidant properties", "May interact with blood thinners"),
            (6, "Nausea and digestion support, anti-inflammatory", "Large amounts may cause stomach upset"),
            (7, "Cooking and traditional health support, digestion aid", "Generally recognized as safe"),
            (8, "Nutritional supplement, anti-inflammatory, blood sugar support", "Consult doctor if pregnant or on medication")
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO medicinal_uses (plant_id, uses, warning) 
            VALUES (?, ?, ?)
        ''', medicinal_data)
        
        # Seed diseases
        diseases_data = [
            ("Root Rot", "Wilting, yellow leaves, soggy soil, bad smell from roots", "Overwatering and poor drainage", "Remove rotten roots, repot in dry well-draining soil, reduce watering"),
            ("Powdery Mildew", "White powder on leaves, leaf distortion", "Fungal infection and poor air circulation", "Remove infected leaves, improve airflow, use neem oil or suitable fungicide"),
            ("Leaf Spot", "Brown/black spots on leaves, yellowing around spots", "Fungal/bacterial infection or wet leaves", "Remove affected leaves, avoid overhead watering, improve air circulation"),
            ("Aphids", "Small insects on stems/leaves, sticky honeydew, curled leaves", "Pest infestation", "Spray with water, use neem oil, insecticidal soap, or ladybugs"),
            ("Yellow Leaves", "Leaves turning yellow, dropping prematurely", "Overwatering, underwatering, nutrient deficiency, poor light", "Check soil moisture, light conditions, and fertilize if needed"),
            ("Brown Leaf Tips", "Brown crispy edges on leaves", "Underwatering, low humidity, fertilizer burn, salt buildup", "Adjust watering, increase humidity, flush soil, reduce fertilizer")
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO diseases (name, symptoms, causes, treatment) 
            VALUES (?, ?, ?, ?)
        ''', diseases_data)
        
        # Seed FAQs
        faqs_data = [
            ("How often should I water aloe vera?", "Water aloe vera once every 2–3 weeks. Let soil dry completely before watering again.", "watering", "aloe vera, watering, frequency"),
            ("Why are my plant leaves turning yellow?", "Yellow leaves can be caused by overwatering, underwatering, lack of sunlight, or nutrient deficiency.", "symptoms", "yellow leaves, problem, troubleshooting"),
            ("What is the best soil for indoor plants?", "Well-draining soil with a mix of compost, sand, and coco peat is ideal for indoor plants.", "soil", "indoor plants, soil mix, potting"),
            ("How much sunlight does mint need?", "Mint grows well in partial sunlight with 3–5 hours of light daily.", "sunlight", "mint, light requirements, partial sun"),
            ("What is root rot?", "Root rot is a disease caused by overwatering where roots decay due to lack of oxygen.", "disease", "root rot, overwatering, fungal"),
            ("How do I treat powdery mildew?", "Remove infected leaves, improve airflow, and apply neem oil or fungicide.", "disease", "powdery mildew, treatment, fungus"),
            ("How often should I water tulsi?", "Keep soil slightly moist but avoid overwatering.", "watering", "tulsi, watering, frequency"),
            ("Can plants grow without sunlight?", "Some plants can survive in low light, but all plants need some light for photosynthesis.", "sunlight", "low light, indoor plants, survival"),
            ("What fertilizer is best for flowering plants?", "A balanced fertilizer with phosphorus helps promote flowering.", "fertilizer", "flowering plants, nutrients, phosphorus"),
            ("How do I propagate mint?", "Cut a stem and place it in water or soil until roots develop.", "propagation", "mint, cuttings, reproduction"),
            ("Why are my plant leaves turning brown?", "Brown leaves are usually caused by underwatering, low humidity, or salt buildup.", "symptoms", "brown leaves, problem, troubleshooting"),
            ("How do I prevent pests in plants?", "Keep plants clean, avoid overwatering, and use neem oil regularly.", "disease", "pests, prevention, neem oil"),
            ("What are beginner-friendly plants?", "Aloe vera, snake plant, mint, tulsi, and pothos are great beginner plants.", "beginner_plants", "beginners, easy plants, starter plants"),
            ("How do I know if my plant needs water?", "Check if the top soil is dry. If dry, water the plant.", "watering", "plant care, moisture check"),
            ("What is the best time to water plants?", "Early morning or evening is best to avoid evaporation.", "watering", "timing, best practices"),
            ("Why is my plant wilting?", "Wilting can be due to too much or too little water.", "symptoms", "wilting, watering issues"),
            ("How do I improve plant growth?", "Provide proper sunlight, water, nutrients, and good soil.", "general", "plant growth, care tips"),
            ("What is compost?", "Compost is organic matter used as fertilizer to improve soil health.", "soil", "compost, organic, fertilizer"),
            ("How do I make compost at home?", "Use kitchen waste like vegetable peels and dry leaves.", "soil", "compost, home, diy"),
            ("What is photosynthesis?", "It is the process by which plants make food using sunlight.", "general", "photosynthesis, plant biology"),
            ("How much water does cactus need?", "Cactus needs very little water, usually once every 2–3 weeks.", "watering", "cactus, succulent, drought"),
            ("Can I use tap water for plants?", "Yes, but let it sit for a few hours to remove chlorine.", "watering", "tap water, chlorine"),
            ("Why are my plant leaves curling?", "Leaf curling can be caused by pests, heat stress, or water issues.", "symptoms", "leaf curling, problem, troubleshooting"),
            ("What is neem oil used for?", "Neem oil is used to control pests and fungal diseases.", "general", "neem oil, pest control"),
            ("How do I repot a plant?", "Gently remove the plant and place it in a larger pot with fresh soil.", "general", "repotting, transplanting"),
            ("What is the best pot size?", "Slightly larger than the root ball to allow growth.", "general", "pot size, container"),
            ("Why is my plant not growing?", "It may lack sunlight, nutrients, or proper watering.", "symptoms", "no growth, troubleshooting"),
            ("How do I fix overwatered plants?", "Let soil dry, remove excess water, and improve drainage.", "watering", "overwatering, fix"),
            ("What are signs of underwatering?", "Dry soil, wilting, and brown leaf edges.", "symptoms", "underwatering, signs"),
            ("How do I increase humidity?", "Use a humidifier or mist plants regularly.", "general", "humidity, moisture, environment"),
            ("What is plant propagation?", "Growing new plants from cuttings or seeds.", "propagation", "reproduction, cuttings"),
            ("Can I grow plants indoors?", "Yes, with proper light and care.", "general", "indoor gardening, houseplants"),
            ("What are medicinal plants?", "Plants used for health benefits, like tulsi and aloe vera.", "medicinal", "health benefits, traditional medicine"),
            ("What is the use of aloe vera?", "It helps with skin care and minor burns.", "medicinal", "aloe vera, skin, burns"),
            ("What is tulsi used for?", "It helps with immunity and respiratory health.", "medicinal", "tulsi, health, immunity"),
            ("How do I remove aphids?", "Spray water or use neem oil.", "disease", "aphids, pests, treatment"),
            ("Why are there holes in my leaves?", "It is usually caused by insects.", "symptoms", "holes in leaves, pests"),
            ("How do I protect plants from heat?", "Provide shade and water regularly.", "general", "heat protection, plant care"),
            ("How do I protect plants from cold?", "Keep them indoors or cover them.", "general", "cold protection, winter care"),
            ("What is mulching?", "Covering soil with organic material to retain moisture.", "soil", "mulch, water retention"),
            ("What is organic fertilizer?", "Natural fertilizer like compost or manure.", "fertilizer", "organic, natural"),
            ("What is chemical fertilizer?", "Artificial fertilizer with nutrients like NPK.", "fertilizer", "chemical, synthetic"),
            ("How often should I fertilize plants?", "Every 2–4 weeks depending on plant type.", "fertilizer", "frequency, schedule"),
            ("What is pruning?", "Cutting parts of plants to promote growth.", "general", "pruning, maintenance"),
            ("Why is pruning important?", "It helps plants grow healthier.", "general", "pruning, benefits"),
            ("What is soil drainage?", "The ability of soil to remove excess water.", "soil", "drainage, water management"),
            ("How do I improve drainage?", "Add sand or perlite.", "soil", "drainage, improvement"),
            ("Can plants survive without fertilizer?", "Yes, but growth may be slow.", "fertilizer", "nutrients, survival"),
            ("What is plant disease?", "Infection affecting plant health.", "disease", "plant health, infection"),
            ("What is fungal infection in plants?", "Disease caused by fungi.", "disease", "fungal, infection"),
            ("How do I treat fungal infections?", "Use fungicides and improve airflow.", "disease", "fungal, treatment"),
            ("What is bacterial disease?", "Infection caused by bacteria.", "disease", "bacterial, infection"),
            ("What is leaf spot?", "Brown or black spots caused by disease.", "disease", "leaf spot, symptoms"),
            ("How do I treat leaf spot?", "Remove affected leaves and avoid wet leaves.", "disease", "leaf spot, treatment"),
            ("What is plant stress?", "Condition when plants are unhealthy.", "symptoms", "stress, plant health"),
            ("What causes plant stress?", "Poor care, pests, or environment.", "symptoms", "stress, causes"),
            ("How do I revive a dying plant?", "Check water, light, and soil conditions.", "general", "revive plant, emergency care"),
            ("What is plant nutrition?", "Nutrients needed for growth.", "general", "nutrition, nutrients"),
            ("What are macronutrients?", "Nitrogen, phosphorus, potassium.", "general", "macronutrients, NPK"),
            ("What are micronutrients?", "Iron, zinc, magnesium.", "general", "micronutrients, minerals"),
            ("Why do plants need nitrogen?", "For leaf growth.", "general", "nitrogen, nutrients, growth"),
            ("Why do plants need phosphorus?", "For roots and flowers.", "general", "phosphorus, nutrients, flowering"),
            ("Why do plants need potassium?", "For overall health.", "general", "potassium, nutrients, health"),
            ("What is soil pH?", "Measure of soil acidity or alkalinity.", "soil", "pH, acidity"),
            ("Why is soil pH important?", "It affects nutrient absorption.", "soil", "pH, nutrients"),
            ("How do I test soil pH?", "Use a soil test kit.", "soil", "pH, testing"),
            ("What is hydroponics?", "Growing plants without soil.", "general", "hydroponics, soil-less"),
            ("Can I grow herbs indoors?", "Yes, with sunlight and water.", "general", "herbs, indoor gardening"),
            ("What is sunlight requirement?", "Amount of light plants need daily.", "sunlight", "light requirements"),
            ("What is full sunlight?", "6–8 hours of direct sunlight.", "sunlight", "full sun, light"),
            ("What is partial sunlight?", "3–5 hours of sunlight.", "sunlight", "partial sun, light"),
            ("What is shade?", "Less than 3 hours of sunlight.", "sunlight", "shade, low light"),
            ("How do I clean plant leaves?", "Wipe with a damp cloth.", "general", "plant care, maintenance"),
            ("Why are leaves dusty?", "Indoor conditions and pollution.", "symptoms", "dusty leaves, cleaning"),
            ("What is transpiration?", "Water loss from leaves.", "general", "transpiration, plant biology"),
            ("Why is transpiration important?", "It helps nutrient movement.", "general", "transpiration, plant biology"),
            ("Can plants feel?", "Plants respond to environment but do not feel like humans.", "general", "plant senses, biology"),
            ("What is plant growth?", "Increase in size and health.", "general", "growth, development"),
            ("How do roots grow?", "Roots grow towards water and nutrients.", "general", "roots, plant biology"),
            ("What is seed germination?", "Growth of a seed into a plant.", "general", "germination, seeds"),
            ("What is watering frequency?", "How often to water plants.", "watering", "frequency"),
            ("What is plant care routine?", "Regular watering, sunlight, and monitoring.", "general", "plant care, routine"),
            ("How do I avoid overwatering?", "Check soil before watering.", "watering", "overwatering, prevention"),
            ("Why are plant leaves dropping?", "Stress or improper care.", "symptoms", "leaf drop, troubleshooting"),
            ("What is plant adaptation?", "Ability to survive in environment.", "general", "adaptation, plant biology"),
            ("What is plant care?", "Maintaining plant health.", "general", "plant care, maintenance"),
            ("How do I grow healthy plants?", "Proper water, light, and nutrients.", "general", "healthy plants, care tips"),
            ("What is potting mix?", "Soil mixture for plants.", "soil", "potting mix"),
            ("What is drainage hole?", "Hole in pot to remove excess water.", "soil", "drainage hole"),
            ("Why is drainage important?", "Prevents root rot.", "soil", "drainage"),
            ("What is sunlight direction?", "Direction where plant gets light.", "sunlight", "light direction"),
            ("Can I move plants often?", "Avoid frequent movement.", "general", "moving plants"),
            ("What is plant lifespan?", "Duration of plant life.", "general", "plant lifespan"),
            ("How do I store seeds?", "Keep in dry, cool place.", "general", "seed storage"),
            ("What is indoor gardening?", "Growing plants inside.", "general", "indoor gardening"),
            ("What is outdoor gardening?", "Growing plants outside.", "general", "outdoor gardening"),
            ("What is plant health?", "Overall condition of plant.", "general", "plant health"),
            ("What is gardening?", "Growing and caring for plants.", "general", "gardening")
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO faqs (question, answer, intent, keywords) 
            VALUES (?, ?, ?, ?)
        ''', faqs_data)
        
        conn.commit()
        conn.close()
    
    def get_faq_by_question(self, question: str):
        """Get FAQ by exact question match"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT question, answer FROM faqs 
            WHERE question LIKE ?
            ORDER BY LENGTH(question) ASC
            LIMIT 1
        ''', (f'%{question}%',))
        
        result = cursor.fetchone()
        conn.close()
        return result
    
    def save_chat_history(self, user_message, bot_response, detected_intent):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_history (user_message, bot_response, detected_intent, created_at) 
            VALUES (?, ?, ?, ?)
        ''', (user_message, bot_response, detected_intent, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def save_learned_fact(self, plant_name, topic, fact):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO user_learned_facts (plant_name, topic, fact, created_at) 
            VALUES (?, ?, ?, ?)
        ''', (plant_name, topic, fact, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def get_learned_facts(self, plant_name=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if plant_name:
            cursor.execute('''
                SELECT plant_name, topic, fact FROM user_learned_facts 
                WHERE plant_name LIKE ? ORDER BY created_at DESC
            ''', (f'%{plant_name}%',))
        else:
            cursor.execute('''
                SELECT plant_name, topic, fact FROM user_learned_facts 
                ORDER BY created_at DESC
            ''')
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_plant_by_name(self, plant_name):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*, pc.watering, pc.sunlight, pc.soil, pc.fertilizer, pc.propagation, pc.common_tips,
                   mu.uses, mu.warning
            FROM plants p
            LEFT JOIN plant_care pc ON p.id = pc.plant_id
            LEFT JOIN medicinal_uses mu ON p.id = mu.plant_id
            WHERE p.name LIKE ?
        ''', (f'%{plant_name}%',))
        
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_disease_by_name(self, disease_name):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM diseases WHERE name LIKE ?
        ''', (f'%{disease_name}%',))
        
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_all_plants(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT name FROM plants ORDER BY name')
        results = cursor.fetchall()
        conn.close()
        return [row[0] for row in results]
    
    def get_all_diseases(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT name FROM diseases ORDER BY name')
        results = cursor.fetchall()
        conn.close()
        return [row[0] for row in results]
