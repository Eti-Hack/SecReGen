from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.services import apk_analyzer, ci_generator
from app.utils.zip_packager import package_tests

router = APIRouter()


@router.get("/download/{session_id}")
async def download_zip(session_id: str):
    session = apk_analyzer.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session introuvable.")
    if not session.tests:
        raise HTTPException(status_code=400, detail="Aucun test généré pour cette session. Appelez d'abord /generate-tests.")

    ci_yaml = ci_generator.generate_ci_yaml(
        session.package_name,
        [t.class_name for t in session.tests],
    )
    zip_bytes = package_tests(
        session.tests,
        session.package_name,
        ci_yaml,
        app_name=session.app_name,
    )

    filename = f"security-tests-{session_id[:8]}.zip"
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
