from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.crew_runner import process_candidates
from app.services.ollama_health import OLLAMA_MODEL, check_ollama

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "service": "ai-hiring-backend"}


@router.get("/ollama-status")
def ollama_status():
    ok, message = check_ollama()
    return {
        "ok": ok,
        "model": OLLAMA_MODEL,
        "message": message if not ok else "Ollama is ready",
    }


@router.post("/rank-candidates")
async def rank_candidates(
    jd_file: UploadFile = File(...),
    resumes: Annotated[list[UploadFile], File()] = ...,
):
    if not resumes:
        raise HTTPException(status_code=400, detail="Upload at least one resume PDF.")

    try:
        return await process_candidates(jd_file, resumes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {exc}",
        ) from exc
