# Obsidian Zettelkasten Manager

A production-grade, spec-driven ingestion pipeline that processes dense multi-modal documents (PDFs) using Google's Gemini Models, performs zero-trust safety checks, and formats them into a highly structured Obsidian vault.

---

## 🛠️ System Architecture

The pipeline consists of modular structural steps that orchestrate ingestion to output:

```mermaid
graph TD
    A[Input PDF] --> B(Agent A: Extractor)
    B -->|Raw JSON| C(Zero-Trust Sanitizer)
    C -->|Sanitized JSON| D(Agent B: Weaver)
    D -->|Markdown Notes| E(Local Vault File Writer)
    E --> F[Zettelkasten Note Vault]
    F -->|Audited via Rubric| G(LLM-as-Judge Evaluator)
    G -->|Dynamic Scorecard| F
```

1. **Agent A: Extractor (`src/agents/extractor.py`)**
   Uses `gemini-2.5-flash` to parse visual designs and breakthrough technical concepts from multi-modal PDFs directly into structured JSON notes.
2. **Security Interceptor (`src/security/sanitizer.py`)**
   A Zero-Trust context hygiene gate checking for path traversal attacks, HTML tags, and prompt injection signatures before allowing file writes.
3. **Agent B: Weaver (`src/agents/weaver.py`)**
   Takes verified payload segments and wraps them into standard YAML front-matter headers matching the `world_spec.yaml` specification.
4. **Local Vault File Writer (`src/tools/file_writer.py`)**
   Safely commits the formatted note files to the local file system.
5. **Evaluation Judge (`src/evaluation/judge.py`)**
   Audits compiled notes dynamically against a metric rubric, updating the note's metadata scorecard.

---

## 📁 Project Structure

```
obsidian-manager/
├── inputs/                      # Source PDF whitepapers
│   └── test0.pdf                # Ingestion test asset
├── sandbox_vault/               # Target Obsidian Vault directory
├── src/
│   ├── agents/
│   │   ├── extractor.py         # Ingestion parser using Google GenAI SDK
│   │   └── weaver.py            # Front-matter and concept formatter
│   ├── evaluation/
│   │   ├── judge.py             # LLM-as-Judge auditor (with 429 retries)
│   │   └── rubric.yaml          # Scorecard grading metrics
│   ├── security/
│   │   └── sanitizer.py         # Injection & path traversal security firewall
│   ├── tools/
│   │   └── file_writer.py       # Commits files to disk
│   └── main.py                  # Pipeline orchestrator
├── world_spec.yaml              # Zettelkasten constraints & requirements
├── GEMINI.md                    # Integration log of bug fixes
└── README.md                    # Documentation (this file)
```

---

## 🚀 Setup & Execution

### 1. Requirements & Prerequisites
Ensure you are using Python 3.10+ and have a valid `GEMINI_API_KEY` set inside a `.env` file in the project root:
```env
GEMINI_API_KEY="your-api-key-here"
```

### 2. Running Ingestion Pipeline
To run the smoke-test integration using the local virtual environment `.venv`:

```powershell
# Set console encoding to UTF-8 to support emoji output in Windows terminal
$env:PYTHONIOENCODING="utf-8"

# Run orchestrator
.venv\Scripts\python src/main.py
```

Generated concept files will be written directly to `sandbox_vault/`.
