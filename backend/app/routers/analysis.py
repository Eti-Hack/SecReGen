from fastapi import APIRouter, HTTPException, UploadFile, File

from app.services import apk_analyzer

router = APIRouter()

_MAX_APK_SIZE = 100 * 1024 * 1024  # 100 Mo


@router.post("/analyze")
async def analyze_apk(file: UploadFile = File(...)):
    if not file.filename or not file.filename.endswith(".apk"):
        raise HTTPException(status_code=400, detail="Le fichier doit être un APK (.apk).")

    data = await file.read()
    if len(data) > _MAX_APK_SIZE:
        raise HTTPException(status_code=413, detail="APK trop volumineux (max 100 Mo).")
    if len(data) == 0:
        raise HTTPException(status_code=400, detail="Fichier vide.")

    try:
        session = await apk_analyzer.analyze_apk(data)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Échec de l'analyse : {exc}") from exc

    return {
        "session_id": session.id,
        "package_name": session.package_name,
        "app_name": session.app_name,
        "findings": [f.model_dump() for f in session.findings],
    }


@router.get("/session/{session_id}")
async def get_session(session_id: str):
    session = apk_analyzer.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session introuvable.")
    return {
        "id": session.id,
        "package_name": session.package_name,
        "app_name": session.app_name,
        "status": session.status,
        "findings_count": len(session.findings),
        "tests_count": len(session.tests),
        "created_at": session.created_at.isoformat(),
    }


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    deleted = apk_analyzer.delete_session(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Session introuvable.")
    return {"deleted": True}
