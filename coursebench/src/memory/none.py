from typing import List, Dict
class NoneMemory:
    def load(self, catalog, profile, rules):
        self.catalog = catalog
        self.by_id = {c.id: c for c in catalog}
        self.taken = set(profile.taken)

    def recall_course(self, query: str, k: int = 15) -> List[str]:
        """Intelligent course search with scoring and ranking"""
        q = query.lower()
        scored_courses = []
        
        for c in self.catalog:
            score = 0
            course_text = f"{c.id} {c.name} {c.dept}".lower()
            
            # Exact matches get highest score
            if q == c.id.lower():
                score += 100
            elif q == c.dept.lower():
                score += 80
            elif q in c.id.lower():
                score += 60
            elif q in c.name.lower():
                score += 40
            elif q in c.dept.lower():
                score += 30
            
            # Keyword matching for common terms
            if 'programming' in q and ('intro' in c.name.lower() or 'cs' in c.dept.lower()):
                score += 50
            elif 'algorithm' in q and 'algorithm' in c.name.lower():
                score += 70
            elif 'data structure' in q and 'data structure' in c.name.lower():
                score += 70
            elif 'math' in q and c.dept.lower() == 'math':
                score += 60
            elif 'calculus' in q and 'calc' in c.name.lower():
                score += 60
            
            # Course number relevance
            if any(char.isdigit() for char in q):
                query_numbers = ''.join(filter(str.isdigit, q))
                if query_numbers and str(c.number).startswith(query_numbers):
                    score += 30
            
            # Boost intro courses for general queries
            if len(q) <= 3 and c.number < 200:
                score += 10
            
            if score > 0:
                scored_courses.append((score, c.id))
        
        # Sort by score (descending) and return top k
        scored_courses.sort(key=lambda x: x[0], reverse=True)
        result_ids = [course_id for _, course_id in scored_courses[:k]]
        
        # If no matches found, return courses from relevant departments
        if not result_ids:
            if 'cs' in q or 'programming' in q or 'computer' in q:
                result_ids = [c.id for c in self.catalog if c.dept == 'CS'][:k]
            elif 'math' in q:
                result_ids = [c.id for c in self.catalog if c.dept == 'MATH'][:k]
            else:
                # Return first k courses as fallback
                result_ids = [c.id for c in self.catalog[:k]]
        
        return result_ids

    def get_prereqs(self, course_id): return self.by_id[course_id].prereqs
    def has_taken(self, course_id): return course_id in self.taken
    def query_degree_counters(self, chosen_ids):
        cnt = {"cs":0, "math":0}
        for cid in chosen_ids:
            d = self.by_id[cid].dept
            if d == "CS": cnt["cs"] += 1
            if d == "MATH": cnt["math"] += 1
        return cnt
