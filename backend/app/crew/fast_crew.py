from crewai import Agent, Crew, Process, Task

from app.crew.llm_config import llm

hiring_analyst = Agent(
    role="AI Hiring Analyst",
    goal=(
        "Evaluate a candidate resume against a job description and return "
        "one structured JSON hiring report."
    ),
    backstory=(
        "You are a senior technical recruiter who produces accurate, "
        "concise JSON reports for hiring systems."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

evaluation_task = Task(
    description=(
        "Evaluate this candidate for the job.\n\n"
        "Job Description:\n{jd}\n\n"
        "Resume:\n{resume}\n\n"
        "Return ONLY one valid JSON object (no markdown) with exactly these keys:\n"
        "- profile: name, email, experience_years, education (array), "
        "roles (array), summary\n"
        "- skills: technical_skills (array), soft_skills (array), "
        "skill_gaps_vs_jd (array)\n"
        "- interview_questions: technical_questions (5 strings), "
        "behavioral_questions (3 strings), system_design_questions (array)\n"
        "- scoring: technical_score, experience_score, relevance_score, "
        "overall_score (0-100 integers), recommendation "
        "(Strong Hire|Hire|Weak Hire|Reject), rationale (string)"
    ),
    expected_output="One JSON object with profile, skills, interview_questions, scoring.",
    agent=hiring_analyst,
)

fast_hiring_crew = Crew(
    agents=[hiring_analyst],
    tasks=[evaluation_task],
    process=Process.sequential,
    verbose=True,
)
