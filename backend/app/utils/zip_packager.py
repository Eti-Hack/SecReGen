import io
import zipfile
from datetime import datetime, timezone

from app.models.test_case import TestCase


def package_tests(
    tests: list[TestCase],
    package_name: str,
    ci_yaml: str,
    app_name: str = "",
) -> bytes:
    """
    Construit un ZIP contenant :
      - les classes de test Java dans src/androidTest/java/<package>/
      - le workflow GitHub Actions
      - un README d'intégration
    """
    buf = io.BytesIO()
    pkg_path = package_name.replace(".", "/")

    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for test in tests:
            java_path = f"security-tests/src/androidTest/java/{pkg_path}/{test.class_name}.java"
            zf.writestr(java_path, test.code)

        zf.writestr(".github/workflows/security-regression.yml", ci_yaml)
        zf.writestr("security-tests/README.md", _readme(tests, package_name, app_name))

    return buf.getvalue()


def _readme(tests: list[TestCase], package_name: str, app_name: str) -> str:
    lines = [
        f"# Tests de régression sécurité — {app_name or package_name}",
        f"\nGénéré le {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC par SecReGen.\n",
        "## Tests inclus\n",
        "| Priorité | Classe | Finding |",
        "|---|---|---|",
    ]
    for t in sorted(tests, key=lambda x: x.priority_rank):
        lines.append(f"| {t.priority_rank} | `{t.class_name}` | {t.finding_id[:8]}… |")

    lines += [
        "\n## Intégration\n",
        "1. Copier `security-tests/src/` dans votre module Android.",
        "2. Copier `.github/workflows/security-regression.yml` à la racine du dépôt.",
        "3. Lancer en local : `./gradlew connectedAndroidTest`",
        "\n> Ces tests échouent si la vulnérabilité est réintroduite.",
    ]
    return "\n".join(lines) + "\n"
