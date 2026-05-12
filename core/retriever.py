import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class BaseRetriever:
    """Abstract Base Class for Retriever (modularity for future VectorDB)"""
    def search(self, query: str, top_k: int = 1):
        raise NotImplementedError

class JSONRetriever(BaseRetriever):
    """Simple TF-IDF based Retriever as a placeholder for a Vector DB"""
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.documents = []
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = None
        self._load_data()

    def _load_data(self):
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"Knowledge silo file not found at {self.file_path}")
        
        with open(self.file_path, 'r', encoding='utf-8') as f:
            self.documents = json.load(f)
            
        # Prepare text for vectorization: title + content + category
        texts = [f"{doc['title']} {doc['content']} {doc['category']}" for doc in self.documents]
        if texts:
            self.tfidf_matrix = self.vectorizer.fit_transform(texts)

    def search(self, query: str, top_k: int = 1):
        if not self.documents or self.tfidf_matrix is None:
            return []
            
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top k indices
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0.01: # minimal threshold to return something relevant
                doc = self.documents[idx].copy()
                doc['score'] = float(similarities[idx])
                results.append(doc)
                
        return results

def get_retriever():
    """Factory method to get the active retriever."""
    # In the future, this can easily be swapped to return a VectorDB retriever
    file_path = os.path.join(os.path.dirname(__file__), '..', 'knowledge_silo.json')
    return JSONRetriever(file_path)
