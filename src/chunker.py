def create_cv_chunks(cv_profile):

    chunks = []

    # -------------------------
    # Projects
    # -------------------------

    for project in cv_profile.projects:

        text = (
            f"Project: {project.title}\n"
            f"Description: {project.description}\n"
            f"Technologies: {', '.join(project.technologies)}"
        )

        chunks.append({
            "text": text,
            "type": "project",
            "title": project.title,
            "source": "resume"
        })

    # -------------------------
    # Professional Experience
    # -------------------------

    for experience in cv_profile.experience:

        text = (
            f"Company: {experience.company}\n"
            f"Role: {experience.role}\n"
            f"Experience Type: {experience.type}\n"
            f"Description: {experience.description}\n"
            f"Technologies: {', '.join(experience.technologies)}"
        )

        chunks.append({
            "text": text,
            "type": "experience",
            "title": f"{experience.company} - {experience.role}",
            "source": "resume"
        })

    # -------------------------
    # Skills
    # -------------------------

    if cv_profile.skills:

        skills_text = (
            "Skills: "
            + ", ".join(cv_profile.skills)
        )

        chunks.append({
            "text": skills_text,
            "type": "skills",
            "title": "Skills",
            "source": "resume"
        })

    # -------------------------
    # Education
    # -------------------------

    for education in cv_profile.education:

        chunks.append({
            "text": f"Education: {education}",
            "type": "education",
            "title": "Education",
            "source": "resume"
        })

    return chunks