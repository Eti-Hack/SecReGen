from __future__ import annotations

from app.models.finding import Finding
from app.utils.secrets_regex import SECRET_PATTERNS

# Namespace XML Android pour accéder aux attributs du manifest
_NS = "{http://schemas.android.com/apk/res/android}"

# Permissions Android classées dangereuses (groupe "dangerous" selon la doc Android)
_DANGEROUS_PERMISSIONS: frozenset[str] = frozenset({
    "android.permission.READ_CONTACTS",
    "android.permission.WRITE_CONTACTS",
    "android.permission.READ_CALL_LOG",
    "android.permission.WRITE_CALL_LOG",
    "android.permission.READ_PHONE_STATE",
    "android.permission.CALL_PHONE",
    "android.permission.SEND_SMS",
    "android.permission.RECEIVE_SMS",
    "android.permission.READ_SMS",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.ACCESS_BACKGROUND_LOCATION",
    "android.permission.CAMERA",
    "android.permission.RECORD_AUDIO",
    "android.permission.READ_EXTERNAL_STORAGE",
    "android.permission.WRITE_EXTERNAL_STORAGE",
    "android.permission.PROCESS_OUTGOING_CALLS",
    "android.permission.GET_ACCOUNTS",
    "android.permission.BODY_SENSORS",
    "android.permission.ACTIVITY_RECOGNITION",
    "android.permission.BLUETOOTH_CONNECT",
    "android.permission.BLUETOOTH_SCAN",
    "android.permission.USE_BIOMETRIC",
    "android.permission.USE_FINGERPRINT",
})


def detect_all_findings(apk, dexes, analysis) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(_detect_dangerous_permissions(apk))
    findings.extend(_detect_exported_components(apk))
    findings.extend(_detect_cleartext_traffic(apk))
    findings.extend(_detect_hardcoded_secrets(dexes))
    findings.extend(_detect_log_leaks(analysis))
    return findings


# ── Détecteurs individuels ──────────────────────────────────────────────────

def _detect_dangerous_permissions(apk) -> list[Finding]:
    findings = []
    try:
        perms = apk.get_uses_permissions()
        for entry in perms:
            perm_name = entry[0] if isinstance(entry, (list, tuple)) else entry
            if perm_name in _DANGEROUS_PERMISSIONS:
                short = perm_name.split(".")[-1]
                findings.append(Finding(
                    category="PERM_DANGEROUS",
                    severity="HIGH",
                    title=f"Permission dangereuse : {short}",
                    description=(
                        f"L'application demande {perm_name}. "
                        "Cette permission donne accès à des données sensibles de l'utilisateur."
                    ),
                    details={"permission": perm_name},
                ))
    except Exception:
        pass
    return findings


def _detect_exported_components(apk) -> list[Finding]:
    findings = []
    try:
        xml = apk.get_android_manifest_xml()
        for tag in ("activity", "service", "receiver", "provider"):
            for elem in xml.iter(tag):
                exported_attr = elem.get(f"{_NS}exported", "")
                name = elem.get(f"{_NS}name", "inconnu")
                has_intent_filter = bool(list(elem.iter("intent-filter")))

                # Un composant est implicitement exporté si il a un intent-filter sans exported="false"
                is_exported = exported_attr == "true" or (has_intent_filter and exported_attr != "false")
                if is_exported:
                    short = name.split(".")[-1]
                    findings.append(Finding(
                        category="EXPORTED_COMPONENT",
                        severity="HIGH",
                        title=f"Composant exporté : {short}",
                        description=(
                            f"Le {tag} {name} est accessible aux applications tierces, "
                            "ce qui peut permettre un accès non autorisé."
                        ),
                        details={"component_type": tag, "component_name": name, "has_intent_filter": has_intent_filter},
                    ))
    except Exception:
        pass
    return findings


def _detect_cleartext_traffic(apk) -> list[Finding]:
    findings = []
    try:
        xml = apk.get_android_manifest_xml()
        app_elem = xml.find("application")
        if app_elem is None:
            return findings

        cleartext = app_elem.get(f"{_NS}usesCleartextTraffic", "")
        if cleartext == "true":
            findings.append(Finding(
                category="CLEARTEXT_TRAFFIC",
                severity="MEDIUM",
                title="Trafic HTTP en clair autorisé (usesCleartextTraffic)",
                description=(
                    "android:usesCleartextTraffic=\"true\" autorise explicitement les connexions HTTP "
                    "non chiffrées, exposant les données en transit."
                ),
                details={"attribute": "usesCleartextTraffic", "value": "true"},
            ))

        # Absence de networkSecurityConfig sur minSdk < 28 (Android 9)
        net_config = app_elem.get(f"{_NS}networkSecurityConfig")
        if not net_config and cleartext != "true":
            try:
                min_sdk = int(apk.get_min_sdk_version() or 0)
            except (ValueError, TypeError):
                min_sdk = 0
            if 0 < min_sdk < 28:
                findings.append(Finding(
                    category="CLEARTEXT_TRAFFIC",
                    severity="MEDIUM",
                    title="Absence de Network Security Config",
                    description=(
                        f"minSdkVersion={min_sdk} sans networkSecurityConfig — "
                        "le trafic HTTP peut être autorisé par défaut sur Android < 9."
                    ),
                    details={"min_sdk": min_sdk},
                ))
    except Exception:
        pass
    return findings


def _detect_hardcoded_secrets(dexes) -> list[Finding]:
    findings = []
    seen: set[str] = set()
    dexes_list = dexes if isinstance(dexes, list) else [dexes]

    for dex in dexes_list:
        try:
            for s in dex.get_strings():
                # get_data() retourne bytes, str() retourne la représentation androguard
                val: str = s.get_data() if hasattr(s, "get_data") else str(s)
                if isinstance(val, bytes):
                    val = val.decode("utf-8", errors="ignore")

                for sp in SECRET_PATTERNS:
                    if sp.pattern.search(val) and val not in seen:
                        seen.add(val)
                        snippet = val[:100] + ("…" if len(val) > 100 else "")
                        findings.append(Finding(
                            category="HARDCODED_SECRET",
                            severity="CRITICAL",
                            title=f"Secret codé en dur : {sp.label}",
                            description=(
                                "Une valeur sensible a été détectée dans le bytecode de l'application. "
                                "Les secrets intégrés au code peuvent être extraits par décompilation."
                            ),
                            details={"pattern_label": sp.label, "snippet": snippet},
                        ))
                        break  # un seul finding par chaîne
        except Exception:
            pass
    return findings


def _detect_log_leaks(analysis) -> list[Finding]:
    findings = []
    # Niveaux de log susceptibles de fuiter en production
    log_levels = [("d", "DEBUG"), ("v", "VERBOSE"), ("i", "INFO")]
    try:
        for method_name, level in log_levels:
            matches = list(analysis.find_methods(
                classname=r"Landroid/util/Log;",
                methodname=method_name,
            ))
            for meth_analysis in matches:
                callers = list(meth_analysis.get_xref_from())
                if callers:
                    findings.append(Finding(
                        category="LOG_LEAK",
                        severity="MEDIUM",
                        title=f"Fuite potentielle via Log.{method_name}()",
                        description=(
                            f"{len(callers)} appel(s) à android.util.Log.{method_name}() détecté(s). "
                            "Les logs de debug peuvent exposer des données sensibles en production."
                        ),
                        details={"level": level, "call_count": len(callers)},
                    ))
                    break  # un finding par niveau suffit
    except Exception:
        pass
    return findings
