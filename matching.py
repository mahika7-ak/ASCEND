def calculate_match(student_skills, required_skills, verified_skills=None):
    """
    Calculates how closely a student's skills match an opportunity.

    Student skills can come from their profile or resume.
    Verified skills are skills confirmed through the quiz.
    """

    # Convert inputs into lowercase sets
    student_skills = {
        skill.strip().lower()
        for skill in student_skills
        if isinstance(skill, str) and skill.strip()
    }

    required_skills = {
        skill.strip().lower()
        for skill in required_skills
        if isinstance(skill, str) and skill.strip()
    }

    verified_skills = {
        skill.strip().lower()
        for skill in (verified_skills or [])
        if isinstance(skill, str) and skill.strip()
    }

    # Handle opportunities with no required skills
    if not required_skills:
        return {
            "percentage": 0,
            "matched_skills": [],
            "missing_skills": [],
            "verified_skills": []
        }

    matched_skills = []
    missing_skills = []
    total_points = 0

    # Calculate points for each required skill
    for skill in required_skills:

        if skill in verified_skills:
            total_points += 1
            matched_skills.append(skill)

        elif skill in student_skills:
            total_points += 0.6
            matched_skills.append(skill)

        else:
            missing_skills.append(skill)

    # Calculate percentage
    percentage = round(
        (total_points / len(required_skills)) * 100,
        2
    )

    return {
        "percentage": percentage,
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "verified_skills": sorted(
            verified_skills.intersection(required_skills)
        )
    }