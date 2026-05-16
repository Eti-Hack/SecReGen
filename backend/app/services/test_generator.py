from __future__ import annotations

import json
import re
import uuid

from app.models.finding import Finding
from app.models.test_case import TestCase
from app.services.llm.base import LLMMessage
from app.services.llm.factory import get_llm_provider
from app.services.llm.prompts import (
    PROMPT_GENERATE_TEST,
    PROMPT_PRIORITIZE_TESTS,
    SYSTEM_TEST_GENERATOR,
)

# Rang de sévérité pour le tri de secours
_SEVERITY_RANK = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}

# Suffixe de classe selon la catégorie
_CLASS_HINTS: dict[str, str] = {
    "PERM_DANGEROUS":     "DangerousPermissionRegressionTest",
    "EXPORTED_COMPONENT": "ExportedComponentRegressionTest",
    "CLEARTEXT_TRAFFIC":  "CleartextTrafficRegressionTest",
    "HARDCODED_SECRET":   "HardcodedSecretRegressionTest",
    "LOG_LEAK":           "LogLeakRegressionTest",
}


async def generate_tests(findings: list[Finding], package_name: str) -> list[TestCase]:
    provider = get_llm_provider()
    tests: list[TestCase] = []

    for finding in findings:
        hint = _class_hint(finding)
        prompt = PROMPT_GENERATE_TEST.format(
            finding_type=finding.category,
            severity=finding.severity,
            title=finding.title,
            description=finding.description,
            details=json.dumps(finding.details, ensure_ascii=False),
            package_name=package_name,
            class_name_hint=hint,
        )
        response = await provider.complete(
            [
                LLMMessage(role="system", content=SYSTEM_TEST_GENERATOR),
                LLMMessage(role="user", content=prompt),
            ],
            max_tokens=2048,
            temperature=0.2,
        )
        code = _strip_code_fences(response.content)
        class_name = _extract_class_name(code) or hint

        tests.append(TestCase(
            id=str(uuid.uuid4()),
            finding_id=finding.id,
            class_name=class_name,
            code=code,
        ))

    return await _prioritize(tests, findings, provider)


# ── Prioritisation ──────────────────────────────────────────────────────────

async def _prioritize(
    tests: list[TestCase],
    findings: list[Finding],
    provider,
) -> list[TestCase]:
    if not tests:
        return tests

    finding_by_id = {f.id: f for f in findings}

    try:
        payload = [
            {
                "id": t.id,
                "finding_id": t.finding_id,
                "severity": finding_by_id[t.finding_id].severity if t.finding_id in finding_by_id else "LOW",
                "title": finding_by_id[t.finding_id].title if t.finding_id in finding_by_id else "",
            }
            for t in tests
        ]
        response = await provider.complete(
            [LLMMessage(role="user", content=PROMPT_PRIORITIZE_TESTS.format(
                tests_json=json.dumps(payload, ensure_ascii=False, indent=2)
            ))],
            max_tokens=1024,
            temperature=0.1,
        )
        raw = _strip_code_fences(response.content)
        # Extraire le tableau JSON même si le LLM ajoute du texte autour
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            rankings: list[dict] = json.loads(match.group())
            rank_map = {r["id"]: (int(r.get("priority_rank", 999)), r.get("rationale", "")) for r in rankings}
            for test in tests:
                rank, rationale = rank_map.get(test.id, (999, ""))
                test.priority_rank = rank
                test.rationale = rationale
            return sorted(tests, key=lambda t: t.priority_rank)
    except Exception:
        pass

    # Tri de secours par sévérité
    return _sort_by_severity(tests, finding_by_id)


def _sort_by_severity(tests: list[TestCase], finding_by_id: dict[str, Finding]) -> list[TestCase]:
    def rank_key(t: TestCase) -> int:
        f = finding_by_id.get(t.finding_id)
        return _SEVERITY_RANK.get(f.severity if f else "LOW", 3)

    sorted_tests = sorted(tests, key=rank_key)
    for i, t in enumerate(sorted_tests, start=1):
        t.priority_rank = i
    return sorted_tests


# ── Helpers ─────────────────────────────────────────────────────────────────

def _class_hint(finding: Finding) -> str:
    base = _CLASS_HINTS.get(finding.category, "SecurityRegressionTest")
    # Rendre unique si plusieurs findings de même catégorie
    short = finding.details.get("permission", finding.details.get("component_name", ""))
    suffix = re.sub(r"[^A-Za-z0-9]", "", short.split(".")[-1]) if short else ""
    return f"{suffix}{base}" if suffix else base


def _strip_code_fences(text: str) -> str:
    """Supprime les balises ```java … ``` éventuellement ajoutées par le LLM."""
    match = re.search(r"```(?:java)?\n(.*?)```", text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()


def _extract_class_name(code: str) -> str | None:
    match = re.search(r"public\s+class\s+(\w+)", code)
    return match.group(1) if match else None
