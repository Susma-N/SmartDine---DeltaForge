from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import random
import re

app = Flask(__name__)
CORS(app)

# Load restaurant data
with open('restaurants.json', 'r') as f:
    restaurants = json.load(f)

def extract_price_preference(query):
    """Extract budget preference from user query with better parsing"""
    query_lower = query.lower()
    
    # Check for specific price mentions
    price_match = re.search(r'under (\d+)', query_lower)
    if price_match:
        price_limit = int(price_match.group(1))
        if price_limit <= 150:
            return 'budget', price_limit
        elif price_limit <= 300:
            return 'moderate', price_limit
        else:
            return 'expensive', price_limit
    
    # Check for keywords
    if any(word in query_lower for word in ['cheap', 'budget', 'affordable', 'inexpensive', 'economical']):
        return 'budget', 200
    elif any(word in query_lower for word in ['expensive', 'premium', 'fancy', 'high-end', 'luxury', 'upscale']):
        return 'expensive', 1000
    elif any(word in query_lower for word in ['moderate', 'mid-range', 'reasonable']):
        return 'moderate', 350
    
    return None, None

def extract_cuisine_preference(query):
    """Extract cuisine type with better matching"""
    query_lower = query.lower()
    cuisine_keywords = {
        'south indian': ['dosa', 'idli', 'vada', 'south indian', 'sambar', 'pongal', 'upma'],
        'north indian': ['paneer', 'naan', 'north indian', 'tandoori', 'butter chicken', 'roti', 'dal'],
        'chinese': ['noodles', 'chinese', 'manchurian', 'fried rice', 'hakka', 'chowmein'],
        'biryani': ['biryani', 'hyderabadi', 'dum'],
        'parotta': ['parotta', 'kothu', 'barotta'],
        'pizza': ['pizza', 'italian'],
        'arabian': ['shawarma', 'arabian', 'al faham', 'kebab', 'kuboos'],
        'continental': ['continental', 'pasta', 'european', 'steak'],
        'bakery': ['bakery', 'cake', 'pastry', 'puff', 'bread']
    }
    
    for cuisine, keywords in cuisine_keywords.items():
        if any(keyword in query_lower for keyword in keywords):
            return cuisine
    return None

def extract_mood_and_context(query):
    """Extract detailed mood, context, and preferences"""
    query_lower = query.lower()
    context = {
        'mood_tags': [],
        'occasion': None,
        'dietary': [],
        'intensity': []
    }
    
    # Mood mapping
    mood_mapping = {
        'comfort': ['comfort', 'homely', 'cozy', 'warm', 'soothing'],
        'spicy': ['spicy', 'hot', 'fire', 'kick'],
        'light': ['light', 'healthy', 'fresh', 'refreshing'],
        'filling': ['filling', 'heavy', 'loaded', 'satisfying', 'hearty'],
        'sweet': ['sweet', 'dessert', 'cake', 'chocolate'],
        'crispy': ['crispy', 'crunchy', 'fried'],
        'cheesy': ['cheese', 'cheesy', 'creamy'],
        'tangy': ['tangy', 'sour', 'citrus'],
        'aromatic': ['aromatic', 'fragrant', 'flavorful']
    }
    
    for mood, keywords in mood_mapping.items():
        if any(keyword in query_lower for keyword in keywords):
            context['mood_tags'].append(mood)
    
    # Occasion detection
    if any(word in query_lower for word in ['date', 'romantic', 'anniversary']):
        context['occasion'] = 'date'
    elif any(word in query_lower for word in ['friends', 'group', 'hangout', 'party']):
        context['occasion'] = 'group'
    elif any(word in query_lower for word in ['quick', 'fast', 'hurry', 'rush']):
        context['occasion'] = 'quick'
    elif any(word in query_lower for word in ['breakfast', 'morning']):
        context['occasion'] = 'breakfast'
    elif any(word in query_lower for word in ['late night', 'midnight', 'night']):
        context['occasion'] = 'late_night'
    
    # Dietary preferences
    if any(word in query_lower for word in ['veg', 'vegetarian']):
        context['dietary'].append('vegetarian')
    if any(word in query_lower for word in ['non-veg', 'chicken', 'mutton', 'meat', 'fish']):
        context['dietary'].append('non-veg')
    
    # Emotional state
    if any(word in query_lower for word in ['sad', 'rough day', 'bad day', 'tired', 'stressed']):
        context['mood_tags'].append('comfort')
        context['intensity'].append('emotional')
    
    return context

def calculate_advanced_score(restaurant, query, price_pref, price_limit, cuisine_pref, context):
    """Advanced scoring with detailed reasoning"""
    score = 0
    reasons = []
    match_details = {
        'price_match': False,
        'cuisine_match': False,
        'mood_match': False,
        'occasion_match': False
    }
    
    # Price match (25%)
    if price_pref and restaurant['price_range'] == price_pref:
        score += 25
        match_details['price_match'] = True
        reasons.append(f"fits your {price_pref} budget")
    
    # Specific price limit check
    if price_limit and restaurant['avg_price'] <= price_limit:
        score += 10
        reasons.append(f"within ₹{price_limit} per person")
    
    # Cuisine match (30%)
    if cuisine_pref:
        if cuisine_pref.lower() in restaurant['cuisine'].lower():
            score += 30
            match_details['cuisine_match'] = True
            reasons.append(f"serves excellent {cuisine_pref}")
        # Check if query cuisine is in tags
        elif cuisine_pref in [tag.lower() for tag in restaurant['tags']]:
            score += 25
            match_details['cuisine_match'] = True
            reasons.append(f"known for their {cuisine_pref}")
    
    # Mood/tag match (25%)
    restaurant_tags = [tag.lower() for tag in restaurant['tags']]
    matched_moods = [mood for mood in context['mood_tags'] if mood in restaurant_tags]
    if matched_moods:
        score += len(matched_moods) * 8
        match_details['mood_match'] = True
        if len(matched_moods) == 1:
            reasons.append(f"perfect for {matched_moods[0]} cravings")
        else:
            reasons.append(f"matches your {' and '.join(matched_moods[:2])} mood")
    
    # Occasion match (15%)
    occasion = context.get('occasion')
    ambiance_lower = restaurant['ambiance'].lower()
    if occasion == 'date' and any(word in ambiance_lower for word in ['romantic', 'elegant', 'cozy']):
        score += 15
        match_details['occasion_match'] = True
        reasons.append("great ambiance for a date")
    elif occasion == 'group' and any(word in ambiance_lower for word in ['spacious', 'casual', 'fun']):
        score += 15
        match_details['occasion_match'] = True
        reasons.append("perfect for hanging out with friends")
    elif occasion == 'quick' and any(word in ambiance_lower for word in ['quick', 'fast']):
        score += 15
        match_details['occasion_match'] = True
        reasons.append("quick service when you're in a hurry")
    
    # Dietary match (10%)
    if 'vegetarian' in context['dietary']:
        if 'vegetarian' in restaurant_tags or 'veg' in restaurant_tags:
            score += 10
            reasons.append("pure vegetarian options")
    if 'non-veg' in context['dietary']:
        if 'non-veg' in restaurant_tags or 'chicken' in restaurant_tags:
            score += 10
            reasons.append("great non-veg dishes")
    
    # Rating boost (5%)
    score += restaurant['rating'] * 3
    
    # Keyword match in description
    query_words = [w for w in query.lower().split() if len(w) > 3]
    description_lower = restaurant['description'].lower()
    keyword_matches = sum(1 for word in query_words if word in description_lower)
    if keyword_matches > 2:
        score += 10
    
    return score, reasons, match_details

def generate_intelligent_recommendation(restaurant, reasons, query, match_details):
    """Generate conversational, intelligent recommendation text"""
    name = restaurant['name']
    
    # Opening phrases based on match quality
    total_matches = sum(match_details.values())
    if total_matches >= 3:
        intros = [
            f"✨ {name} is an excellent match!",
            f"🎯 {name} checks all your boxes!",
            f"Perfect choice - try {name}!",
            f"You'll love {name}!"
        ]
    elif total_matches >= 2:
        intros = [
            f"I'd recommend {name}",
            f"Check out {name}",
            f"{name} would be a great fit",
            f"Consider {name}"
        ]
    else:
        intros = [
            f"How about {name}?",
            f"{name} could work",
            f"You might like {name}"
        ]
    
    intro = random.choice(intros)
    
    # Build the reasoning
    if len(reasons) >= 3:
        reason_text = f" It {reasons[0]}, {reasons[1]}, and {reasons[2]}"
    elif len(reasons) == 2:
        reason_text = f" It {reasons[0]} and {reasons[1]}"
    elif len(reasons) == 1:
        reason_text = f" It {reasons[0]}"
    else:
        reason_text = ""
    
    # Add personality based on query context
    personality_additions = []
    
    query_lower = query.lower()
    
    if 'rough day' in query_lower or 'sad' in query_lower or 'tired' in query_lower:
        personality_additions.append(f"Their {restaurant['popular_dishes'][0]} is pure comfort in a plate")
    elif 'date' in query_lower:
        personality_additions.append(f"The ambiance is intimate and the food won't disappoint")
    elif 'friends' in query_lower or 'group' in query_lower:
        personality_additions.append(f"Great portions and perfect for sharing")
    elif 'quick' in query_lower or 'fast' in query_lower:
        personality_additions.append(f"They're known for quick service without compromising quality")
    elif 'spicy' in query_lower:
        personality_additions.append(f"Fair warning - their spice levels are legit!")
    elif 'cheap' in query_lower or 'budget' in query_lower:
        personality_additions.append(f"Incredible value for money - your wallet will thank you")
    
    # Add dish recommendation
    top_dish = restaurant['popular_dishes'][0]
    personality_additions.append(f"Don't miss their {top_dish}")
    
    # Combine everything
    personality = ". " + random.choice(personality_additions) if personality_additions else ""
    
    full_text = f"{intro}.{reason_text}. {personality}."
    
    return full_text

@app.route('/recommend', methods=['POST'])
def recommend():
    """Enhanced recommendation endpoint with AI intelligence"""
    data = request.json
    query = data.get('query', '').strip()
    
    if not query:
        return jsonify({'error': 'Please tell me what you\'re craving'}), 400
    
    # Extract all preferences
    price_pref, price_limit = extract_price_preference(query)
    cuisine_pref = extract_cuisine_preference(query)
    context = extract_mood_and_context(query)
    
    # Calculate scores for all restaurants
    scored_restaurants = []
    for restaurant in restaurants:
        score, reasons, match_details = calculate_advanced_score(
            restaurant, query, price_pref, price_limit, cuisine_pref, context
        )
        recommendation_text = generate_intelligent_recommendation(
            restaurant, reasons, query, match_details
        )
        
        scored_restaurants.append({
            **restaurant,
            'match_score': score,
            'recommendation': recommendation_text,
            'match_details': match_details
        })
    
    # Sort by score and get top 3
    scored_restaurants.sort(key=lambda x: x['match_score'], reverse=True)
    top_recommendations = scored_restaurants[:3]
    
    # Generate AI assistant message
    ai_message = f"Based on your craving for \"{query}\", here are my top recommendations:"
    
    return jsonify({
        'query': query,
        'ai_message': ai_message,
        'recommendations': top_recommendations,
        'context_detected': {
            'price': price_pref,
            'cuisine': cuisine_pref,
            'mood': context['mood_tags'],
            'occasion': context['occasion']
        }
    })

@app.route('/surprise', methods=['GET'])
def surprise_me():
    """Smart surprise with diverse cuisines"""
    # Filter high-rated restaurants
    high_rated = [r for r in restaurants if r['rating'] >= 4.2]
    
    # Pick 3 random ones with different cuisines
    selected = []
    used_cuisines = set()
    
    random.shuffle(high_rated)
    for restaurant in high_rated:
        if restaurant['cuisine'] not in used_cuisines and len(selected) < 3:
            surprise_messages = [
                f"🎲 Surprise pick: {restaurant['name']}! Their {restaurant['popular_dishes'][0]} is absolutely divine",
                f"✨ How about trying {restaurant['name']}? Trust me on this one - their {restaurant['popular_dishes'][0]} won't disappoint",
                f"🎯 {restaurant['name']} just popped into my mind! Known for incredible {restaurant['popular_dishes'][0]}",
            ]
            recommendation_text = random.choice(surprise_messages) + f". {restaurant['description']}"
            
            selected.append({
                **restaurant,
                'recommendation': recommendation_text
            })
            used_cuisines.add(restaurant['cuisine'])
    
    return jsonify({
        'ai_message': "Feeling adventurous? Here are some amazing surprises for you! 🎉",
        'recommendations': selected
    })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy', 
        'restaurants_loaded': len(restaurants),
        'message': 'SmartDine AI is ready to help! 🍽️'
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)