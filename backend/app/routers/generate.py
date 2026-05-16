import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.services import apk_analyzer, test_generator
from app.services.llm.base import LLMMessage
from app.services.llm.factory import get_llm_provider

router = APIRouter()


class GenerateRequest(BaseModel):
    session_id: str
    finding_ids: list[str]


@router.post("/generate-tests")
async def generate_tests(body: GenerateRequest):
    session = apk_analyzer.get_session(body.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session introuvable.")

    findings = [f for f in session.findings if f.id in set(body.finding_ids)]
    if not findings:
        raise HTTPException(status_code=400, detail="Aucune finding sélectionnée ou IDs invalides.")

    session.status = "generating"
    try:
        tests = await test_generator.generate_tests(findings, session.package_name)
        session.tests = tests
        session.status = "done"
    except Exception as exc:
        session.status = "ready"
        raise HTTPException(status_code=500, detail=f"Erreur de génération : {exc}") from exc

    return {
        "session_id": session.id,
        "tests": [t.model_dump() for t in tests],
    }


@router.get("/llm/info")
async def llm_info():
    provider = get_llm_provider()
    t0 = time.monotonic()
    latency_ms = None
    try:
        await provider.complete([LLMMessage(role="user", content="ping")], max_tokens=1)
        latency_ms = round((time.monotonic() - t0) * 1000)
    except Exception:
        pass

    return {
        "provider": settings.llm_provider,
        "model": settings.llm_model or "défaut",
        "latency_ms": latency_ms,
    }
