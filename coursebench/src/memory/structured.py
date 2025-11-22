import sqlite3

class StructuredMemory:
    def load(self, catalog, profile, rules):
        self.catalog = catalog
        self.by_id = {c.id: c for c in catalog}
        self.conn = sqlite3.connect(":memory:")
        c = self.conn.cursor()
        c.execute("CREATE TABLE courses(id TEXT PRIMARY KEY, name TEXT, dept TEXT, number INT, credits INT, timeslot TEXT)")
        c.execute("CREATE TABLE prereqs(course_id TEXT, req_id TEXT)")
        c.execute("CREATE TABLE taken(course_id TEXT)")
        c.execute("CREATE TABLE current_plan(course_id TEXT)")  # For reflective memory
        for course in catalog:
            c.execute("INSERT INTO courses VALUES (?,?,?,?,?,?)",
                      (course.id, course.name, course.dept, course.number, course.credits, course.timeslot))
            for p in course.prereqs:
                c.execute("INSERT INTO prereqs VALUES (?,?)", (course.id, p))
        for t in profile.taken:
            c.execute("INSERT INTO taken VALUES (?)", (t,))
        self.conn.commit()

    def recall_course(self, query: str, k: int = 15):
        q = f"%{query}%"
        cur = self.conn.execute(
            "SELECT id FROM courses WHERE id LIKE ? OR name LIKE ? OR dept LIKE ? LIMIT ?",
            (q, q, q, k)
        )
        rows = [r[0] for r in cur.fetchall()]
        return rows

    def get_prereqs(self, course_id):
        cur = self.conn.execute("SELECT req_id FROM prereqs WHERE course_id=?", (course_id,))
        return [r[0] for r in cur.fetchall()]

    def has_taken(self, course_id):
        cur = self.conn.execute("SELECT 1 FROM taken WHERE course_id=?", (course_id,))
        return cur.fetchone() is not None

    def query_degree_counters(self, chosen_ids):
        q_marks = ",".join(["?"]*len(chosen_ids)) if chosen_ids else "''"
        cur = self.conn.execute(f"SELECT dept, COUNT(*) FROM courses WHERE id IN ({q_marks}) GROUP BY dept", chosen_ids or [""])
        counts = {"cs":0,"math":0}
        for dept, cnt in cur.fetchall():
            if dept=="CS": counts["cs"]=cnt
            if dept=="MATH": counts["math"]=cnt
        return counts
