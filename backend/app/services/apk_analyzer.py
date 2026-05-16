from __future__ import annotations

import asyncio
import shutil
import uuid
from pathlib import Path

from app.models.session import Session
from app.services.finding_detector import detect_all_findings

_TEMP_BASE = Path("/tmp/secregen")

# Stockage en mémoire des sessions (suffisant pour une démo)
_sessions: dict[str, Session] = {}


async def analyze_apk(file_bytes: bytes) -> Session:
    """Sauvegarde l'APK, lance l'analyse androguard dans un thread, retourne la session."""
    session_id = str(uuid.uuid4())
    session_dir = _TEMP_BASE / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    apk_path = session_dir / "app.apk"
    apk_path.write_bytes(file_bytes)

    session = await asyncio.to_thread(_analyze_sync, str(apk_path), session_id)
    _sessions[session_id] = session
    return session


def _analyze_sync(apk_path: str, session_id: str) -> Session:
    """Exécuté dans un thread — androguard est synchrone et CPU-intensif."""
    from androguard.misc import AnalyzeAPK  # import local : ne pas utiliser ailleurs

    apk, dexes, analysis = AnalyzeAPK(apk_path)
    findings = detect_all_findings(apk, dexes, analysis)

    return Session(
        id=session_id,
        apk_path=apk_path,
        package_name=apk.get_package() or "inconnu",
        app_name=apk.get_app_name() or "inconnu",
        findings=findings,
    )


def get_session(session_id: str) -> Session | None:
    return _sessions.get(session_id)


def delete_session(session_id: str) -> bool:
    session = _sessions.pop(session_id, None)
    if session:
        session_dir = Path(session.apk_path).parent
        shutil.rmtree(session_dir, ignore_errors=True)
        return True
    return False
