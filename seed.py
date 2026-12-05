from database import get_db

opportunities = [
    (
        "Python Developer Internship",
        "Internship",
        "Build applications using Python.",
        "Python,SQL,Git",
        "Basic programming knowledge",
        "2027-01-15",
        "https://example.com/python-internship"
    ),
    (
        "Web Development Hackathon",
        "Hackathon",
        "Create a web application.",
        "HTML,CSS,JavaScript,React",
        "Open to college students",
        "2027-02-10",
        "https://example.com/web-hackathon"
    ),
    (
        "Machine Learning Workshop",
        "Event",
        "Learn machine learning fundamentals.",
        "Python,Machine Learning,SQL",
        "Basic Python knowledge",
        "2027-02-20",
        "https://example.com/ml-workshop"
    ),
    (
        "Student Innovation Scholarship",
        "Scholarship",
        "Scholarship opportunity for student innovators.",
        "Python,Communication,Problem Solving",
        "Check official eligibility requirements",
        "2027-03-01",
        "https://example.com/scholarship"
    )
]

questions = [
    (
        "Python",
        "Which keyword is used to define a function?",
        "function",
        "def",
        "define",
        "fun",
        "B"
    ),
    (
        "Python",
        "Which data type stores key-value pairs?",
        "List",
        "Tuple",
        "Dictionary",
        "Set",
        "C"
    ),
    (
        "Python",
        "Which symbol starts a comment?",
        "//",
        "#",
        "/*",
        "<!--",
        "B"
    ),
    (
        "SQL",
        "Which command retrieves data from a table?",
        "GET",
        "OPEN",
        "SELECT",
        "FETCH ALL",
        "C"
    ),
    (
        "SQL",
        "Which clause filters records?",
        "ORDER BY",
        "WHERE",
        "GROUP BY",
        "JOIN",
        "B"
    ),
    (
        "HTML",
        "Which tag creates a hyperlink?",
        "<p>",
        "<a>",
        "<h1>",
        "<img>",
        "B"
    ),
    (
        "HTML",
        "Which tag creates a line break?",
        "<br>",
        "<hr>",
        "<break>",
        "<line>",
        "A"
    ),
    (
        "JavaScript",
        "Which keyword allows reassignment?",
        "const",
        "let",
        "fixed",
        "static",
        "B"
    ),
    (
        "JavaScript",
        "Which method selects an element by its ID?",
        "getElementById",
        "getClass",
        "queryId",
        "selectElement",
        "A"
    )
]


def seed_database():
    conn = get_db()
    cursor = conn.cursor()

    cursor.executemany("""
        INSERT OR IGNORE INTO opportunities
        (title, type, description, skills, eligibility, deadline, link)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, opportunities)

    cursor.executemany("""
        INSERT OR IGNORE INTO questions
        (skill, question, option_a, option_b,
         option_c, option_d, answer)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, questions)

    conn.commit()
    conn.close()

    print("Sample opportunities and questions added!")


if __name__ == "__main__":
    seed_database()