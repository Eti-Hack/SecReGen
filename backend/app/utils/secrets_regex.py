import re
from typing import NamedTuple


class SecretPattern(NamedTuple):
    pattern: re.Pattern
    label: str


# Patterns ordonnés du plus spécifique au plus générique
SECRET_PATTERNS: list[SecretPattern] = [
    SecretPattern(re.compile(r'AIza[0-9A-Za-z\-_]{35}'),                           "Clé API Google"),
    SecretPattern(re.compile(r'AKIA[0-9A-Z]{16}'),                                  "Clé d'accès AWS"),
    SecretPattern(re.compile(r'ghp_[0-9a-zA-Z]{36}'),                               "Token GitHub Personal"),
    SecretPattern(re.compile(r'sk_live_[0-9a-zA-Z]{24,}'),                          "Clé Stripe live"),
    SecretPattern(re.compile(r'-----BEGIN (?:RSA |EC )?PRIVATE KEY-----'),           "Clé privée PEM"),
    SecretPattern(re.compile(r'(?i)(?:password|passwd|pwd)\s*[=:]\s*["\']([^"\']{6,})["\']'), "Mot de passe en clair"),
    SecretPattern(re.compile(r'(?i)(?:api_?key|apikey|secret_?key)\s*[=:]\s*["\']([^"\']{8,})["\']'), "Clé API générique"),
    SecretPattern(re.compile(r'(?i)(?:access_?token|auth_?token|bearer)\s*[=:]\s*["\']([^"\']{8,})["\']'), "Token d'authentification"),
    SecretPattern(re.compile(r'(?i)(?:jdbc|mysql|postgres|mongodb)://[^@\s]*:[^@\s]+@'), "Chaîne de connexion BDD"),
    SecretPattern(re.compile(r'[Ee]y[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}'), "Token JWT"),
]
