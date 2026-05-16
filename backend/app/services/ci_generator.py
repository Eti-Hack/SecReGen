def generate_ci_yaml(package_name: str, test_class_names: list[str]) -> str:
    """Génère un workflow GitHub Actions pour exécuter les tests de régression sécurité."""
    classes_arg = ",".join(f"{package_name}.{cls}" for cls in test_class_names) if test_class_names else "*SecurityTest*"

    return f"""\
name: Security Regression Tests

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  # Tests unitaires (sans émulateur, rapides)
  security-unit-tests:
    name: Unit security tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
          cache: gradle

      - name: Run security unit tests
        run: ./gradlew test --tests "{package_name}.*RegressionTest"

  # Tests instrumentés (avec émulateur Android)
  security-instrumented-tests:
    name: Instrumented security tests
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
          cache: gradle

      - name: Run instrumented security tests
        uses: reactivecircus/android-emulator-runner@v2
        with:
          api-level: 29
          target: default
          arch: x86_64
          script: >-
            ./gradlew connectedAndroidTest
            -Pandroid.testInstrumentationRunnerArguments.class={classes_arg}

      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: security-test-results
          path: app/build/reports/androidTests/
"""
