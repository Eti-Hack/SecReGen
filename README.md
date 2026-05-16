# SecReGen — Security Regression Test Generator for Android

> Automatically convert Android APK vulnerabilities into executable JUnit 4 regression tests, prioritized by severity and ready to drop into your CI/CD pipeline.

---

## Overview

**SecReGen** is an open-source web application that closes the gap between static security analysis and actionable developer output. Given an Android APK binary, it:

1. Performs **static analysis** (Androguard) to detect five vulnerability categories
2. Calls a configurable **Large Language Model** to generate compilable JUnit 4 test classes for each finding
3. **Prioritizes** tests by correction urgency
4. Packages everything in a **ZIP archive** with a GitHub Actions CI/CD workflow included

Once integrated into your Android project, the generated tests block any future commit that reintroduces a known vulnerability.

---

## Features

| Capability | Details |
|---|---|
| APK binary analysis | No source code required |
| 5 vulnerability categories | Dangerous permissions, exported components, cleartext traffic, hardcoded secrets, log leaks |
| Multi-provider LLM | Claude, OpenAI, Ollama (offline), OpenAI-compatible, `claude_code` subprocess |
| LLM-based prioritization | Severity ranking with deterministic fallback |
| CI/CD ready | GitHub Actions workflow included in the ZIP |
| Dark mode UI | CSS token system, no heavy UI library |
| Fully offline | Set `LLM_PROVIDER=ollama` with a local model |
| Open source | MIT License |

---

## Architecture

```
+--------------------------------------------------+
|                   WEB BROWSER                    |
|  +--------------------------------------------+  |
|  |        React 18 + Vite  (port 5173)         |  |
|  |  UploadZone -> FindingsList -> TestPreview  |  |
|  +--------------------------------------------+  |
+----------------------|---------------------------+
                       | HTTP/JSON (Vite proxy -> 8000)
+----------------------|---------------------------+
|                      v                           |
|          FastAPI Python (port 8000)              |
|  +-----------+  +---------------+  +-----------+ |
|  |  /analyze |  |/generate-tests|  |  /download| |
|  +-----+-----+  +-------+-------+  +------+----+ |
|        |                |                 |       |
|  +-----v-----+  +-------v-------+  +------v----+ |
|  |apk_analyzer|  |test_generator |  |zip_packager| |
|  |(androguard)|  |  + LLM layer  |  |+ci_generator| |
|  +-----------+  +---------------+  +-----------+ |
+--------------------------------------------------+
                       |
              +--------v---------+
              |   LLM Provider   |
              |claude_code|ollama|
              |    | openai      |
              +------------------+
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- One of: Ollama (offline), Anthropic API key, or OpenAI API key

### Installation

```bash
# Clone the repository
git clone https://github.com/Eti-Hack/SecReGen.git
cd SecReGen

# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Frontend (separate terminal)
cd frontend
npm install
```

### Configuration

Copy the example environment file and edit it:

```bash
cp .env.example .env
```

| Variable | Description | Example |
|---|---|---|
| `LLM_PROVIDER` | Active LLM provider | `ollama`, `anthropic`, `claude_code` |
| `ANTHROPIC_API_KEY` | Anthropic API key | `sk-ant-...` |
| `OPENAI_API_KEY` | OpenAI API key | `sk-...` |
| `OLLAMA_BASE_URL` | Ollama server URL | `http://localhost:11434` |
| `LLM_MODEL` | Model name | `qwen2.5-coder:7b` |
| `LLM_BASE_URL` | OpenAI-compatible base URL | `https://api.mistral.ai/v1` |

**Quick start with Ollama (fully offline):**

```bash
ollama pull qwen2.5-coder:7b
# In .env:
# LLM_PROVIDER=ollama
# LLM_MODEL=qwen2.5-coder:7b
```

### Run

```bash
# Terminal 1 — backend
cd backend && source venv/bin/activate
uvicorn main:app --reload --port 8000

# Terminal 2 — frontend
cd frontend && npm run dev
```

Open **http://localhost:5173** in your browser.

---

## Usage

1. **Upload** your APK file (drag & drop or click)
2. **Review** the detected findings, sorted by severity (CRITICAL → LOW)
3. **Select** the findings you want to generate tests for (all selected by default)
4. Click **Generate Tests** — the LLM produces a prioritized JUnit 4 test class for each finding
5. **Download** the ZIP package and drop it into your Android project

### What's in the ZIP

```
security-tests-<id>.zip
├── security-tests/
│   ├── src/androidTest/java/<package>/
│   │   ├── HardcodedSecretRegressionTest.java
│   │   ├── ExportedComponentRegressionTest.java
│   │   └── ...
│   └── README.md          ← Priority table + integration instructions
└── .github/
    └── workflows/
        └── security-regression.yml   ← GitHub Actions CI/CD
```

---

## Detected Vulnerability Categories

| ID | Severity | Detection source |
|---|---|---|
| `PERM_DANGEROUS` | HIGH | Manifest `<uses-permission>` |
| `EXPORTED_COMPONENT` | HIGH | Manifest `android:exported` + intent-filter |
| `CLEARTEXT_TRAFFIC` | MEDIUM | Manifest `usesCleartextTraffic` / minSdkVersion |
| `HARDCODED_SECRET` | CRITICAL | Regex scan on DEX string table |
| `LOG_LEAK` | MEDIUM | Androguard cross-reference graph |

---

## API Endpoints

| Method | URL | Description |
|---|---|---|
| `POST` | `/api/analyze` | Upload APK → session + findings |
| `POST` | `/api/generate-tests` | Generate tests for selected findings |
| `GET` | `/api/download/{session_id}` | Download ZIP package |
| `GET` | `/api/session/{session_id}` | Session state |
| `DELETE` | `/api/session/{session_id}` | Clean up temp files |
| `GET` | `/api/llm/info` | Active provider + latency |

---

## LLM Providers

Switch provider with a single environment variable — no code changes needed.

| `LLM_PROVIDER` | Description | Required |
|---|---|---|
| `claude_code` | Uses local `claude` CLI subprocess | Nothing (uses your CLI session) |
| `anthropic` | Anthropic SDK (async) | `ANTHROPIC_API_KEY` |
| `openai` | OpenAI SDK (async) | `OPENAI_API_KEY` |
| `ollama` | Local Ollama server | `OLLAMA_BASE_URL` |
| `openai_compatible` | Any OpenAI-compatible API | `LLM_BASE_URL`, `LLM_MODEL` |
| `mock` | Fixed response (for tests) | Nothing |

---

## Running Tests

```bash
cd backend
pytest
# 49 tests — 49 passed — 0 failures
```

Tests are organized in three layers:
- **Unit**: secret detection regex patterns (`test_secrets_regex.py`)
- **Service**: Androguard mock objects (`test_finding_detector.py`)
- **Integration**: FastAPI `TestClient` with mock provider (`test_api.py`)

---

## Project Structure

```
SecReGen/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── app/
│       ├── config.py
│       ├── routers/          # analysis.py, generate.py, download.py
│       ├── services/
│       │   ├── apk_analyzer.py
│       │   ├── finding_detector.py
│       │   ├── test_generator.py
│       │   ├── ci_generator.py
│       │   └── llm/
│       │       ├── base.py        # LLMProvider ABC
│       │       ├── factory.py     # Provider selection via .env
│       │       ├── prompts.py     # All prompts centralized here
│       │       └── providers/     # anthropic, openai, ollama, mock, claude_code
│       ├── models/            # finding.py, test_case.py, session.py
│       └── utils/             # secrets_regex.py, zip_packager.py
└── frontend/
    └── src/
        ├── App.jsx
        ├── lib/api.js
        ├── components/
        │   ├── ui/            # Button, Card, Badge, Progress, Tabs, GlassPanel
        │   ├── Layout/        # AppShell, TopBar, StatusBar
        │   └── *.jsx          # UploadZone, FindingsList, FindingCard, TestPreview
        └── styles/
            ├── tokens.css     # All CSS custom properties (light + dark)
            └── index.css
```

---

## Authors

| Name | Institution |
|---|---|
| Etienne Didier Dansou | ENSA Marrakech |
| Ali Darkaoui | ENSA Marrakech |
| Salah Eddine Bouaanane | ENSA Marrakech |
| Yao Landry Dossah | ENSA Marrakech |

**Field:** Cybersecurity and Embedded Telecommunication Systems Engineering  
**Supervisor:** Prof. Mohamed Lachgar  
**Head of programme:** Prof. Omar Achbaro

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
