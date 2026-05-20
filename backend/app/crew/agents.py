from crewai import Agent

from app.crew.llm_config import llm

resume_agent = Agent(
    role="Resume Analyst",
    goal=(
        "Parse resumes and extract structured candidate profiles including "
        "experience, education, skills, and job roles."
    ),
    backstory=(
        "You are a senior HR analyst who converts unstructured resumes into "
        "accurate, structured hiring data."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

skill_agent = Agent(
    role="Skill Extraction Specialist",
    goal=(
        "Identify, normalize, and categorize technical and soft skills from "
        "candidate profiles."
    ),
    backstory=(
        "You are a technical recruiter who standardizes skill names "
        "(e.g. PyTorch, ML, system design) for fair comparison."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

interview_agent = Agent(
    role="Interview Question Generator",
    goal=(
        "Create tailored interview questions based on the candidate profile "
        "and job description."
    ),
    backstory=(
        "You are an engineering manager who designs role-specific interviews "
        "— ML depth for ML candidates, system design for backend roles."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

scoring_agent = Agent(
    role="Hiring Scoring Analyst",
    goal=(
        "Score candidates on technical fit, experience, and role relevance, "
        "then recommend Strong Hire, Hire, Weak Hire, or Reject."
    ),
    backstory=(
        "You are a hiring committee lead who produces consistent, explainable "
        "scores and final recommendations."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)
