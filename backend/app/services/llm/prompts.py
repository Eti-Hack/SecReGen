# Tous les prompts LLM de l'application sont définis ici.

SYSTEM_TEST_GENERATOR = """\
Tu es un expert en sécurité mobile Android et en tests automatisés (JUnit 4 + Espresso/UIAutomator).
Tu génères des tests de régression ciblant des vulnérabilités de sécurité spécifiques.
Réponds UNIQUEMENT avec le code Java complet, sans bloc markdown, sans explication.
Le code doit être compilable et inclure les imports nécessaires.\
"""

PROMPT_GENERATE_TEST = """\
Génère une classe de test JUnit 4 pour la vulnérabilité Android suivante.

Type        : {finding_type}
Sévérité    : {severity}
Titre       : {title}
Description : {description}
Détails     : {details}
Package APK : {package_name}

Exigences :
- Nom de classe : {class_name_hint}
- Annotation @RunWith(AndroidJUnit4.class) si instrumented, @Test pour chaque cas
- Le test doit ÉCHOUER si la vulnérabilité est présente, PASSER si elle est corrigée
- Commentaires en français expliquant la logique de vérification
- Imports complets (androidx.test.*, org.junit.*, android.*)

Réponds uniquement avec le code Java, sans backticks ni explication.\
"""

PROMPT_PRIORITIZE_TESTS = """\
Classe les tests de sécurité suivants par ordre de priorité de correction.
Critères : impact (CRITICAL > HIGH > MEDIUM > LOW), exploitabilité, surface d'attaque.

Tests :
{tests_json}

Retourne un tableau JSON valide UNIQUEMENT, avec exactement ce format :
[
  {{"id": "<test_id>", "priority_rank": 1, "rationale": "Raison courte en français"}},
  ...
]

Tous les IDs doivent être présents. priority_rank commence à 1 (le plus critique).\
"""
