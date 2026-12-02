from database.models import Question

# (question text, category, expected keywords)
QUESTIONS = [
    ("What is Object-Oriented Programming?", "Java",
     ["object", "class", "inheritance", "polymorphism", "encapsulation", "abstraction"]),
    ("Explain the difference between an abstract class and an interface in Java.", "Java",
     ["abstract", "interface", "implements", "extends", "multiple inheritance", "method"]),
    ("What is the difference between ArrayList and LinkedList?", "Java",
     ["array", "linked", "index", "insertion", "deletion", "memory"]),
    ("What is Spring Boot and why is it used?", "Java",
     ["spring", "boot", "auto-configuration", "dependency injection", "rest", "embedded server"]),
    ("What is a REST API?", "Web",
     ["http", "get", "post", "stateless", "resource", "json"]),
    ("What is the difference between SQL and NoSQL databases?", "Database",
     ["table", "schema", "relational", "document", "scalability", "query"]),
    ("Explain primary key and foreign key.", "Database",
     ["unique", "table", "reference", "relationship", "constraint"]),
    ("What is normalization in databases?", "Database",
     ["redundancy", "table", "normal form", "anomaly", "dependency"]),
    ("What are lists and tuples in Python?", "Python",
     ["list", "tuple", "mutable", "immutable", "ordered"]),
    ("What is multithreading?", "Java",
     ["thread", "concurrent", "process", "synchronization", "parallel"]),
    ("Explain the difference between a process and a thread.", "OS",
     ["process", "thread", "memory", "shared", "context switch"]),
    ("What is a data structure? Give examples.", "DSA",
     ["array", "stack", "queue", "linked list", "tree", "graph"]),
    ("Tell me about yourself.", "HR",
     ["education", "skills", "project", "internship", "goal"]),
    ("What are your strengths and weaknesses?", "HR",
     ["strength", "weakness", "improve", "learning", "example"]),
    ("Why should we hire you?", "HR",
     ["skills", "team", "learn", "contribute", "company"]),
]


def seed_questions(db):
    """Insert the starter questions, but only if the table is empty."""
    if db.query(Question).count() > 0:
        return
    for text, category, keywords in QUESTIONS:
        db.add(Question(text=text, category=category, keywords=keywords))
    db.commit()
