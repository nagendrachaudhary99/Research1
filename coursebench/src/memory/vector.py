from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

class VectorMemory:
    def load(self, catalog, profile, rules):
        self.catalog = catalog
        self.by_id = {c.id: c for c in catalog}
        self.taken = set(profile.taken)
        texts, self.ids = [], []
        for c in catalog:
            txt = f"{c.id} {c.name} {c.dept} {c.number} prereqs {' '.join(c.prereqs)}"
            texts.append(txt)
            self.ids.append(c.id)
        self.vec = TfidfVectorizer()
        self.mat = self.vec.fit_transform(texts)

    def recall_course(self, query, k: int = 15):
        qv = self.vec.transform([query])
        sims = (self.mat @ qv.T).toarray().ravel()
        top = np.argsort(-sims)[:k]
        return [self.ids[i] for i in top if sims[i] > 0] or self.ids[:k]

    def get_prereqs(self, course_id): return self.by_id[course_id].prereqs
    def has_taken(self, course_id): return course_id in self.taken
    def query_degree_counters(self, chosen_ids):
        cnt = {"cs":0, "math":0}
        for cid in chosen_ids:
            d = self.by_id[cid].dept
            if d == "CS": cnt["cs"] += 1
            if d == "MATH": cnt["math"] += 1
        return cnt
