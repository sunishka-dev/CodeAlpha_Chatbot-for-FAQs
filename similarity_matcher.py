import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from nlp_processor import FAQProcessor

class FAQMatcher:
    def __init__(self):
        self.processor = FAQProcessor()
        self.processor.load_faqs()
        self.vectorizer, self.tfidf_matrix = self.processor.prepare_tfidf()
    
    def find_best_match(self, user_query, threshold=0.2):
        """Find the best matching FAQ for user query"""
        # Preprocess user query
        processed_query = self.processor.get_preprocessed_query(user_query)
        
        # Transform query to TF-IDF
        query_vector = self.vectorizer.transform([processed_query])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Get the index of the most similar FAQ
        best_match_idx = np.argmax(similarities)
        best_score = similarities[best_match_idx]
        
        # Return result if above threshold
        if best_score >= threshold:
            return {
                'question': self.processor.questions[best_match_idx],
                'answer': self.processor.answers[best_match_idx],
                'score': float(best_score),
                'category': self.processor.faqs[best_match_idx]['category'],
                'id': self.processor.faqs[best_match_idx]['id']
            }
        else:
            return {
                'question': user_query,
                'answer': "I'm sorry, I couldn't find a relevant answer. Could you please rephrase your question?",
                'score': float(best_score),
                'category': 'No match',
                'id': -1
            }
    
    def find_top_matches(self, user_query, top_n=3):
        """Find top N matching FAQs"""
        processed_query = self.processor.get_preprocessed_query(user_query)
        query_vector = self.vectorizer.transform([processed_query])
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Get top N indices
        top_indices = np.argsort(similarities)[-top_n:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0.1:  # Minimum threshold
                results.append({
                    'question': self.processor.questions[idx],
                    'answer': self.processor.answers[idx],
                    'score': float(similarities[idx]),
                    'category': self.processor.faqs[idx]['category']
                })
        
        return results