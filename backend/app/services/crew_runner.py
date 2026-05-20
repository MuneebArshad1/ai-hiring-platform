import logging
import os
import uuid
from typing import Any

from fastapi import UploadFile

from app.services.ollama_health import check_ollama
from app.services.pdf_loader import extract_text
from app.services.ranking import rank_candidates
from app.utils.file_utils import ensure_temp_dir
from app.utils.json_parser import crew_output_text, extract_json

logger = logging.getLogger(__name__)

MAX_TEXT_CHARS = 6_000
USE_RAG = os.getenv("USE_RAG", "false").lower() in ("1", "true", "yes")
CREW_MODE = os.getenv("CREW_MODE", "fast").lower()


def _get_crew():
    if CREW_MODE == "full":
        from app.crew.crew import hiring_crew

        return hiring_crew
    from app.crew.fast_crew import fast_hiring_crew

    return fast_hiring_crew


def _parse_fast_output(crew_result: Any) -> dict[str, dict[str, Any]]:
    raw = crew_output_text(crew_result)
    data = extract_json(raw) or {}
    return {
        "profile": data.get("profile", {}) if isinstance(data.get("profile"), dict) else {},
        "skills": data.get("skills", {}) if isinstance(data.get("skills"), dict) else {},
        "interview_questions": (
            data.get("interview_questions", {})
            if isinstance(data.get("interview_questions"), dict)
            else {}
        ),
        "scoring": data.get("scoring", {}) if isinstance(data.get("scoring"), dict) else data,
    }


def _parse_task_outputs(crew_result: Any) -> dict[str, dict[str, Any]]:
    if CREW_MODE != "full":
        return _parse_fast_output(crew_result)

    keys = ("profile", "skills", "interview_questions", "scoring")
    parsed: dict[str, dict[str, Any]] = {key: {} for key in keys}

    tasks_output = getattr(crew_result, "tasks_output", None) or []
    for index, task_output in enumerate(tasks_output[:4]):
        raw = crew_output_text(task_output)
        data = extract_json(raw) or {}
        parsed[keys[index]] = data

    if not parsed["scoring"]:
        final_raw = crew_output_text(crew_result)
        parsed["scoring"] = extract_json(final_raw) or {}

    return parsed


def _maybe_index_rag(doc_id: str, text: str) -> None:
    if not USE_RAG:
        return
    try:
        from app.rag.vector_db import add_text

        add_text(doc_id, text)
    except Exception as exc:
        logger.warning("RAG skipped: %s", exc)


def _trim(text: str) -> str:
    text = (text or "").strip()
    if len(text) <= MAX_TEXT_CHARS:
        return text
    return text[:MAX_TEXT_CHARS] + "\n\n[truncated for memory limits]"


async def process_candidates(
    jd_file: UploadFile,
    resumes: list[UploadFile],
) -> dict[str, Any]:
    ok, message = check_ollama()
    if not ok:
        raise RuntimeError(message)

    crew = _get_crew()
    temp_dir = ensure_temp_dir()

    jd_path = temp_dir / f"jd_{uuid.uuid4().hex}_{jd_file.filename}"
    jd_path.write_bytes(await jd_file.read())
    jd_text = _trim(extract_text(str(jd_path)))
    if not jd_text:
        raise ValueError("Could not read text from the job description PDF.")

    _maybe_index_rag("job_description", jd_text)

    evaluations: list[dict[str, Any]] = []

    for resume in resumes:
        logger.info("Evaluating %s (%s mode)", resume.filename, CREW_MODE)
        resume_path = temp_dir / f"resume_{uuid.uuid4().hex}_{resume.filename}"
        resume_path.write_bytes(await resume.read())
        resume_text = _trim(extract_text(str(resume_path)))
        if not resume_text:
            raise ValueError(f"Could not read text from resume: {resume.filename}")

        _maybe_index_rag(resume.filename, resume_text)

        try:
            crew_result = crew.kickoff(
                inputs={"jd": jd_text, "resume": resume_text},
            )
        except Exception as exc:
            detail = str(exc).lower()
            if "kv cache" in detail or "allocate" in detail or "memory" in detail:
                raise RuntimeError(
                    "Ollama ran out of memory. Close 'ollama run mistral' terminal, "
                    "use the Ollama desktop app only, close other programs, or set "
                    "OLLAMA_MODEL=llama3.2:1b in backend/.env"
                ) from exc
            raise RuntimeError(
                f"AI pipeline failed for {resume.filename}: {exc}"
            ) from exc

        sections = _parse_task_outputs(crew_result)
        scoring = sections["scoring"]
        overall_score = int(scoring.get("overall_score", 0) or 0)
        recommendation = str(scoring.get("recommendation", "Unknown"))

        evaluations.append(
            {
                "candidate": resume.filename,
                "profile": sections["profile"],
                "skills": sections["skills"],
                "interview_questions": sections["interview_questions"],
                "scoring": scoring,
                "overall_score": overall_score,
                "recommendation": recommendation,
                "raw_output": crew_output_text(crew_result),
            }
        )
        logger.info("Finished %s — score %s", resume.filename, overall_score)

    ranked = rank_candidates(evaluations)

    return {
        "job_description_preview": jd_text[:500],
        "candidates": evaluations,
        "ranking": ranked,
        "pipeline_mode": CREW_MODE,
    }
