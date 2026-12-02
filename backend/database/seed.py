from database.models import Question

# (question text, category, expected keywords)
# Keywords are matched as text inside the transcript, so they are lowercase and specific.
QUESTIONS = [
    # ---------- Java ----------
    ("What is Object-Oriented Programming?", "Java",
     ["object", "class", "inheritance", "polymorphism", "encapsulation", "abstraction"]),
    ("Explain the difference between an abstract class and an interface in Java.", "Java",
     ["abstract", "interface", "implements", "extends", "multiple inheritance", "method"]),
    ("What is the difference between ArrayList and LinkedList?", "Java",
     ["array", "linked", "index", "insertion", "deletion", "memory"]),
    ("What is Spring Boot and why is it used?", "Java",
     ["spring", "boot", "auto-configuration", "dependency injection", "embedded server", "starter"]),
    ("What is multithreading?", "Java",
     ["thread", "concurrent", "process", "synchronization", "parallel"]),
    ("What is the difference between JDK, JRE and JVM?", "Java",
     ["jdk", "jre", "jvm", "bytecode", "compiler", "runtime"]),
    ("What is the difference between checked and unchecked exceptions?", "Java",
     ["checked", "unchecked", "compile time", "runtime", "try", "catch", "throws"]),
    ("How does a HashMap work internally in Java?", "Java",
     ["hash", "bucket", "key", "value", "collision", "equals", "hashcode"]),
    ("What is the difference between String, StringBuilder and StringBuffer?", "Java",
     ["immutable", "mutable", "thread safe", "string pool", "synchronized", "performance"]),
    ("What is garbage collection in Java?", "Java",
     ["memory", "heap", "unused", "object", "automatic", "reference"]),
    ("What is the difference between method overloading and method overriding?", "Java",
     ["overloading", "overriding", "compile time", "runtime", "parameters", "subclass"]),
    ("What does the static keyword mean in Java?", "Java",
     ["static", "class level", "memory", "instance", "shared", "without object"]),
    ("What is dependency injection?", "Java",
     ["dependency", "injection", "inversion of control", "loose coupling", "constructor", "container"]),

    # ---------- Python ----------
    ("What are lists and tuples in Python?", "Python",
     ["list", "tuple", "mutable", "immutable", "ordered"]),
    ("What is a decorator in Python?", "Python",
     ["function", "wrapper", "decorator", "modify", "behavior", "without changing"]),
    ("What are generators in Python?", "Python",
     ["generator", "yield", "iterator", "lazy", "memory", "next"]),
    ("What is the Global Interpreter Lock in Python?", "Python",
     ["global interpreter lock", "thread", "one thread", "cpython", "multiprocessing", "bytecode"]),
    ("What is the difference between a shallow copy and a deep copy?", "Python",
     ["shallow", "deep", "copy", "nested", "reference", "independent"]),
    ("What is a list comprehension and why is it useful?", "Python",
     ["comprehension", "list", "loop", "concise", "expression", "readable"]),

    # ---------- DSA ----------
    ("What is a data structure? Give examples.", "DSA",
     ["array", "stack", "queue", "linked list", "tree", "graph"]),
    ("What is the difference between a stack and a queue?", "DSA",
     ["stack", "queue", "lifo", "fifo", "push", "pop", "enqueue"]),
    ("How does binary search work?", "DSA",
     ["sorted", "middle", "half", "logarithmic", "compare", "search"]),
    ("What is the difference between BFS and DFS?", "DSA",
     ["breadth", "depth", "queue", "stack", "graph", "traversal", "level"]),
    ("What is Big O notation?", "DSA",
     ["time complexity", "space complexity", "worst case", "growth", "input size", "efficiency"]),
    ("What is recursion? What are its advantages and disadvantages?", "DSA",
     ["function", "calls itself", "base case", "stack", "memory", "recursive"]),
    ("How does a hash table work?", "DSA",
     ["hash function", "key", "value", "collision", "bucket", "constant time"]),
    ("Explain the difference between merge sort and quick sort.", "DSA",
     ["divide", "conquer", "pivot", "merge", "worst case", "n log n"]),
    ("What is a binary search tree?", "DSA",
     ["node", "left", "right", "smaller", "greater", "search", "insert"]),

    # ---------- Database ----------
    ("What is the difference between SQL and NoSQL databases?", "Database",
     ["table", "schema", "relational", "document", "scalability", "query"]),
    ("Explain primary key and foreign key.", "Database",
     ["unique", "table", "reference", "relationship", "constraint"]),
    ("What is normalization in databases?", "Database",
     ["redundancy", "table", "normal form", "anomaly", "dependency"]),
    ("What are ACID properties in a database?", "Database",
     ["atomicity", "consistency", "isolation", "durability", "transaction"]),
    ("What are the different types of SQL joins?", "Database",
     ["inner join", "left join", "right join", "full join", "matching", "rows"]),
    ("What is an index in a database and why is it used?", "Database",
     ["index", "faster", "search", "query", "performance", "slows"]),
    ("What is the difference between DELETE, TRUNCATE and DROP?", "Database",
     ["delete", "truncate", "drop", "rows", "structure", "rollback"]),

    # ---------- Web ----------
    ("What is a REST API?", "Web",
     ["http", "stateless", "resource", "json", "endpoint", "restful"]),
    ("What is the difference between HTTP and HTTPS?", "Web",
     ["encryption", "secure", "certificate", "ssl", "tls", "port"]),
    ("What is the difference between cookies, sessions and JWT?", "Web",
     ["cookie", "session", "token", "server", "browser", "stateless"]),
    ("What is the virtual DOM in React?", "Web",
     ["virtual dom", "real dom", "diffing", "update", "efficient", "render"]),
    ("What is the difference between props and state in React?", "Web",
     ["props", "state", "component", "read only", "parent", "changes"]),
    ("What is CORS and why is it needed?", "Web",
     ["origin", "browser", "cross", "security", "header", "policy"]),
    ("What happens when you type a URL into a browser?", "Web",
     ["dns", "server", "request", "response", "ip address", "render"]),

    # ---------- OS ----------
    ("Explain the difference between a process and a thread.", "OS",
     ["process", "thread", "memory", "shared", "context switch"]),
    ("What is a deadlock and how can it be prevented?", "OS",
     ["deadlock", "mutual exclusion", "hold and wait", "circular wait", "resource", "preemption"]),
    ("What is virtual memory and paging?", "OS",
     ["virtual memory", "paging", "page table", "frame", "disk", "ram"]),
    ("What are CPU scheduling algorithms?", "OS",
     ["round robin", "first come", "shortest job", "priority", "scheduler", "waiting time"]),

    # ---------- Networks ----------
    ("Explain the OSI model.", "Networks",
     ["seven layers", "physical", "network", "transport", "application", "data link"]),
    ("What is the difference between TCP and UDP?", "Networks",
     ["tcp", "udp", "reliable", "connection", "faster", "handshake"]),
    ("What is DNS and how does it work?", "Networks",
     ["domain name", "ip address", "resolver", "name server", "lookup", "cache"]),

    # ---------- HR ----------
    ("Tell me about yourself.", "HR",
     ["education", "skills", "project", "internship", "goal"]),
    ("What are your strengths and weaknesses?", "HR",
     ["strength", "weakness", "improve", "learning", "example"]),
    ("Why should we hire you?", "HR",
     ["skills", "team", "learn", "contribute", "company"]),
    ("Describe a challenging project and how you handled it.", "HR",
     ["challenge", "problem", "solution", "team", "result", "learned"]),
    ("Tell me about a time you had a conflict in a team.", "HR",
     ["conflict", "listened", "communicate", "resolved", "team", "outcome"]),
    ("Where do you see yourself in five years?", "HR",
     ["growth", "skills", "career", "learn", "responsibility", "goal"]),
    ("Tell me about a time you failed and what you learned.", "HR",
     ["failure", "mistake", "learned", "improved", "responsibility", "next time"]),
    ("How do you handle pressure and tight deadlines?", "HR",
     ["prioritize", "plan", "deadline", "calm", "time management", "communicate"]),
]


def seed_questions(db):
    """Add any missing questions and refresh category/keywords of existing ones.

    Questions are matched by their text, so running this on every start is safe:
    it never creates duplicates and never touches saved practice sessions.
    """
    existing = {q.text: q for q in db.query(Question).all()}
    for text, category, keywords in QUESTIONS:
        question = existing.get(text)
        if question is None:
            db.add(Question(text=text, category=category, keywords=keywords))
        else:
            question.category = category
            question.keywords = keywords
    db.commit()