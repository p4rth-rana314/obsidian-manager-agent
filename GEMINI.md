# GEMINI Integration Log - Bug Fixes & Improvements

This log documents the errors, missing components, and architectural improvements made to fix the Obsidian Manager Zettelkasten ingestion pipeline.

## 1. What Was Missing & Broken

- **Missing Sanitizer Implementation**: `src/security/sanitizer.py` was empty (0 bytes) despite being imported in `src/main.py`. This caused an immediate pipeline `ImportError` on start.
- **Incorrect/Deprecated Model Configurations**: Both the Extractor and Sanitizer/Judge agents referenced `gemini-flash` or `gemini-1.5-flash` which returned `404 NOT_FOUND` errors inside the v1beta Google GenAI SDK.
- **Specification Incompleteness (`world_spec.yaml`)**: The system failed to output `source_material` in the YAML front-matter, which is a strictly required field under `world_spec.yaml`'s `required_frontmatter_fields`.
- **Missing Quota / Rate-Limit Resilience**: The LLM-as-Judge evaluation ran consecutive requests in a tight loop. This quickly exhausted the free tier quota (5 requests per minute per model), causing `429 RESOURCE_EXHAUSTED` failures for downstream notes.
- **Incorrect Smoke Test Path**: `src/main.py` pointed to a non-existent `inputs/test_input.pdf` file instead of the existing `inputs/test0.pdf` asset.

---

## 2. Changes Made

### A. Core Architecture & Verification
- **Implemented Zero-Trust Interception Layer**: Populated `src/security/sanitizer.py` with a firewall containing:
  - Regex detection for path traversal (`..`, `/`, `\`) in note titles and concept links.
  - Signature-based checks for common indirect prompt injections (e.g., `<script>`, `ignore previous instructions`).
  - LLM-based semantic firewall analysis using the modern GenAI SDK.
- **Corrected Model Standard**: Migrated all LLM generation/auditing calls in the codebase to use `gemini-2.5-flash` instead of `gemini-1.5-flash` or `gemini-flash`.
- **Integrated Rate-Limit Retry Middleware**: Integrated an exponential backoff retry loop in `src/evaluation/judge.py` to automatically capture `429 Resource Exhausted` exceptions and wait before retrying evaluation.
- **Corrected Ingestion Target**: Modified the runner script `src/main.py` to target the existing test asset `inputs/test0.pdf`.

### B. Specification Alignment
- **Extractor Metadata Ingestion**: Updated `src/agents/extractor.py` to intercept the output JSON and inject `source_material` matching the source name.
- **Weaver Front-Matter Generation**: Updated `src/agents/weaver.py` to include `source_material: "{note.get('source_material')}"` in the compiled markdown notes' front-matter headers.
