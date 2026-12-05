RESOURCES = {
    "python": {
        "name": "Python Tutorial",
        "url": "https://www.w3schools.com/python/"
    },
    "java": {
        "name": "Java Tutorial",
        "url": "https://www.w3schools.com/java/"
    },
    "c": {
        "name": "C Programming",
        "url": "https://www.learn-c.org/"
    },
    "c++": {
        "name": "C++ Tutorial",
        "url": "https://www.w3schools.com/cpp/"
    },
    "sql": {
        "name": "SQL Tutorial",
        "url": "https://www.w3schools.com/sql/"
    },
    "html": {
        "name": "HTML Guide",
        "url": "https://developer.mozilla.org/en-US/docs/Web/HTML"
    },
    "css": {
        "name": "CSS Guide",
        "url": "https://developer.mozilla.org/en-US/docs/Web/CSS"
    },
    "javascript": {
        "name": "JavaScript Guide",
        "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript"
    },
    "machine learning": {
        "name": "Machine Learning Crash Course",
        "url": "https://developers.google.com/machine-learning/crash-course"
    },
    "flask": {
        "name": "Flask Documentation",
        "url": "https://flask.palletsprojects.com/"
    },
    "react": {
        "name": "React Documentation",
        "url": "https://react.dev/learn"
    },
    "git": {
        "name": "Git Documentation",
        "url": "https://git-scm.com/doc"
    }
}


def get_resources(missing_skills):
    recommendations = []

    for skill in missing_skills:
        key = skill.lower()

        if key in RESOURCES:
            recommendations.append({
                "skill": skill,
                "resource": RESOURCES[key]["name"],
                "link": RESOURCES[key]["url"]
            })

    return recommendations