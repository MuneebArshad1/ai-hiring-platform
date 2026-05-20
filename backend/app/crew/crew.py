from crewai import Crew, Process

from app.crew.agents import (
    interview_agent,
    resume_agent,
    scoring_agent,
    skill_agent,
)
from app.crew.tasks import (
    interview_task,
    resume_task,
    scoring_task,
    skill_task,
)

hiring_crew = Crew(
    agents=[resume_agent, skill_agent, interview_agent, scoring_agent],
    tasks=[resume_task, skill_task, interview_task, scoring_task],
    process=Process.sequential,
    verbose=True,
)
