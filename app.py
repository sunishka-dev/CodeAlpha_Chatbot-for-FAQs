from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
import json
from similarity_matcher import FAQMatcher
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Initialize FAQ matcher
matcher = FAQMatcher()

@app.route('/')
def home():
    """Render the main chat interface"""
    categories = matcher.processor.get_all_categories()
    return render_template('index.html', categories=categories)

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        # Get best matching answer
        result = matcher.find_best_match(user_message)
        
        # Prepare response
        response = {
            'user_message': user_message,
            'bot_response': result['answer'],
            'matched_question': result['question'],
            'confidence': result['score'],
            'category': result['category'],
            'timestamp': datetime.now().strftime('%H:%M'),
            'is_fallback': result['id'] == -1
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/faqs', methods=['GET'])
def get_faqs():
    """Get all FAQs for display"""
    faqs = matcher.processor.faqs
    return jsonify({'faqs': faqs})

@app.route('/suggest', methods=['POST'])
def get_suggestions():
    """Get suggested questions based on query"""
    data = request.get_json()
    query = data.get('query', '')
    
    if len(query) < 2:
        return jsonify({'suggestions': []})
    
    # Find matching questions
    suggestions = []
    for faq in matcher.processor.faqs:
        if query.lower() in faq['question'].lower():
            suggestions.append(faq['question'])
    
    return jsonify({'suggestions': suggestions[:5]})  # Return top 5

if __name__ == '__main__':
    app.run(debug=True, port=5000)