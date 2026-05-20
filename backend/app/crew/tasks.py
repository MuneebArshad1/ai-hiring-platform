from crewai import Task

from app.crew.agents import (
    interview_agent,
    resume_agent,
    scoring_agent,
    skill_agent,
)

resume_task = Task(
    description=(
        "Analyze the candidate resume against the job description.\n\n"
        "Job Description:\n{jd}\n\n"
        "Resume:\n{resume}\n\n"
        "Extract and return ONLY valid JSON with these keys:\n"
        "- name (string)\n"
        "- email (string or null)\n"
        "- experience_years (number)\n"
        "- education (array of strings)\n"
        "- roles (array of strings)\n"
        "- skills_mentioned (array of strings)\n"
        "- summary (string)"
    ),
    expected_output="Valid JSON object with candidate profile fields.",
    agent=resume_agent,
)

skill_task = Task(
    description=(
        "Using the resume analysis, extract and normalize skills.\n"
        "Return ONLY valid JSON with:\n"
        "- technical_skills (array of normalized strings)\n"
        "- soft_skills (array of strings)\n"
        "- skill_gaps_vs_jd (array of strings missing from candidate)"
    ),
    expected_output="Valid JSON with normalized technical and soft skills.",
    agent=skill_agent,
    context=[resume_task],
)

interview_task = Task(
    description=(
        "Using the profile and skills, generate interview questions aligned "
        "with the job description.\n\n"
        "Job Description:\n{jd}\n\n"
        "Return ONLY valid JSON with:\n"
        "- technical_questions (array of 5 strings)\n"
        "- behavioral_questions (array of 3 strings)\n"
        "- system_design_questions (array of 2 strings, empty if not relevant)"
    ),
    expected_output="Valid JSON with tailored interview questions.",
    agent=interview_agent,
    context=[resume_task, skill_task],
)

scoring_task = Task(
    description=(
        "Score the candidate for the role described in the job description.\n\n"
        "Job Description:\n{jd}\n\n"
        "Return ONLY valid JSON with:\n"
        "- technical_score (0-100 integer)\n"
        "- experience_score (0-100 integer)\n"
        "- relevance_score (0-100 integer)\n"
        "- overall_score (0-100 integer, weighted average)\n"
        "- recommendation (one of: Strong Hire, Hire, Weak Hire, Reject)\n"
        "- rationale (string, 2-3 sentences)"
    ),
    expected_output=(
        "Valid JSON with scores, recommendation, and rationale."
    ),
    agent=scoring_agent,
    context=[resume_task, skill_task, interview_task],
)
