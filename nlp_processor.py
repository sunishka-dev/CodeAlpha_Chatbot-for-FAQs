import re
import string
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
import json

class FAQProcessor:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        self.vectorizer = TfidfVectorizer()
        self.faqs = []
        self.questions = []
        self.answers = []
        self.tfidf_matrix = None
        
    def load_faqs(self, filepath='faq_data.json'):
        """Load FAQs from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.faqs = data['faqs']
            self.questions = [faq['question'] for faq in self.faqs]
            self.answers = [faq['answer'] for faq in self.faqs]
        return self.faqs
    
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove stopwords and lemmatize
        tokens = [self.lemmatizer.lemmatize(token) 
                 for token in tokens 
                 if token not in self.stop_words and len(token) > 2]
        
        return ' '.join(tokens)
    
    def prepare_tfidf(self):
        """Prepare TF-IDF matrix for all FAQs"""
        # Preprocess all questions
        processed_questions = [self.preprocess_text(q) for q in self.questions]
        
        # Create TF-IDF matrix
        self.tfidf_matrix = self.vectorizer.fit_transform(processed_questions)
        return self.vectorizer, self.tfidf_matrix
    
    def get_preprocessed_query(self, query):
        """Preprocess user query"""
        return self.preprocess_text(query)
    
    def get_all_categories(self):
        """Get unique categories from FAQs"""
        return list(set(faq['category'] for faq in self.faqs))