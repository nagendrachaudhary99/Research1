"""
Simple Vector Memory Implementation
No external dependencies - uses basic text similarity
"""

import re
from collections import Counter
from typing import List, Dict, Set
import math


class SimpleVectorMemory:
    """
    Simple vector-based memory using TF-IDF-like scoring without external dependencies
    """
    
    def __init__(self):
        self.catalog = []
        self.by_id = {}
        self.taken = set()
        self.course_texts = {}
        self.vocabulary = set()
        self.idf_scores = {}
    
    def load(self, catalog, profile, rules):
        """Load course catalog and build text index"""
        self.catalog = catalog
        self.by_id = {c.id: c for c in catalog}
        self.taken = set(profile.taken)
        
        # Build course text representations
        self.course_texts = {}
        all_words = []
        
        for course in catalog:
            # Create text representation
            text = f"{course.id} {course.name} {course.dept} {course.number}"
            if course.prereqs:
                text += f" prereqs {' '.join(course.prereqs)}"
            
            # Tokenize and clean
            words = self._tokenize(text.lower())
            self.course_texts[course.id] = words
            all_words.extend(words)
        
        # Build vocabulary and IDF scores
        self._build_vocabulary(all_words)
        self._compute_idf_scores()
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        # Remove punctuation and split
        text = re.sub(r'[^\w\s]', ' ', text)
        words = text.split()
        
        # Filter out very short words and numbers-only
        words = [w for w in words if len(w) > 1 and not w.isdigit()]
        
        return words
    
    def _build_vocabulary(self, all_words: List[str]):
        """Build vocabulary from all words"""
        self.vocabulary = set(all_words)
    
    def _compute_idf_scores(self):
        """Compute IDF scores for vocabulary"""
        doc_count = len(self.catalog)
        
        for word in self.vocabulary:
            # Count documents containing this word
            docs_with_word = sum(1 for course_words in self.course_texts.values() 
                               if word in course_words)
            
            # Compute IDF
            if docs_with_word > 0:
                self.idf_scores[word] = math.log(doc_count / docs_with_word)
            else:
                self.idf_scores[word] = 0
    
    def _compute_tf_idf_vector(self, words: List[str]) -> Dict[str, float]:
        """Compute TF-IDF vector for a list of words"""
        word_counts = Counter(words)
        total_words = len(words)
        
        tf_idf = {}
        for word in self.vocabulary:
            tf = word_counts.get(word, 0) / total_words if total_words > 0 else 0
            idf = self.idf_scores.get(word, 0)
            tf_idf[word] = tf * idf
        
        return tf_idf
    
    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Compute cosine similarity between two TF-IDF vectors"""
        # Compute dot product
        dot_product = sum(vec1.get(word, 0) * vec2.get(word, 0) for word in self.vocabulary)
        
        # Compute magnitudes
        mag1 = math.sqrt(sum(val ** 2 for val in vec1.values()))
        mag2 = math.sqrt(sum(val ** 2 for val in vec2.values()))
        
        # Avoid division by zero
        if mag1 == 0 or mag2 == 0:
            return 0
        
        return dot_product / (mag1 * mag2)
    
    def recall_course(self, query: str, k: int = 15) -> List[str]:
        """
        Retrieve courses using vector similarity
        
        Args:
            query: Search query
            k: Number of courses to return
            
        Returns:
            List of course IDs ranked by similarity
        """
        if not self.catalog:
            return []
        
        # Tokenize query
        query_words = self._tokenize(query.lower())
        if not query_words:
            return list(self.by_id.keys())[:k]
        
        # Compute query TF-IDF vector
        query_vector = self._compute_tf_idf_vector(query_words)
        
        # Compute similarities with all courses
        similarities = []
        for course_id, course_words in self.course_texts.items():
            course_vector = self._compute_tf_idf_vector(course_words)
            similarity = self._cosine_similarity(query_vector, course_vector)
            similarities.append((similarity, course_id))
        
        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[0], reverse=True)
        
        # Return top k course IDs with non-zero similarity
        results = []
        for sim, course_id in similarities:
            if sim > 0 and len(results) < k:
                results.append(course_id)
        
        # If no similar courses found, return first k courses
        if not results:
            results = list(self.by_id.keys())[:k]
        
        return results
    
    def get_prereqs(self, course_id: str) -> List[str]:
        """Get prerequisites for a course"""
        return self.by_id[course_id].prereqs if course_id in self.by_id else []
    
    def has_taken(self, course_id: str) -> bool:
        """Check if student has taken a course"""
        return course_id in self.taken
    
    def query_degree_counters(self, chosen_ids: List[str]) -> Dict[str, int]:
        """Count courses by department"""
        cnt = {"cs": 0, "math": 0}
        for cid in chosen_ids:
            if cid in self.by_id:
                dept = self.by_id[cid].dept
                if dept == "CS":
                    cnt["cs"] += 1
                elif dept == "MATH":
                    cnt["math"] += 1
        return cnt
    
    def count(self) -> int:
        """Get number of courses in memory"""
        return len(self.catalog)
