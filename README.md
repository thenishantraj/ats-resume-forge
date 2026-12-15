---
title: ATS Resume Forge
emoji: 📄
colorFrom: indigo
colorTo: emerald
sdk: docker
app_port: 7860
pinned: false
---

# ATS Resume Forge

Self-contained **ATS Resume Tailor & 1-Page LaTeX Compiler** built by **Nishant Raj**.

## Features
- **Single Source of Truth:** Reads `Organized_Career_Vault/master_profile.json` locally (with a self-contained copy in `data/master_profile.json` for Hugging Face Spaces / Docker).
- **1-Page Auto-Fit Enforcement:** Compiles via `tectonic` and verifies `len(pages) == 1` with `pypdf`, automatically compacting if needed.
- **Cloud API Endpoint (`POST /api/tailor-resume`):** Accepts `{"job_title", "company", "job_description", "api_secret"}` (validated against `FORGE_API_SECRET`) and returns a tailored 1-page `application/pdf`.
- **Interactive Web UI:** Dark/Light mode, ATS Match Score gauge, live PDF preview, LaTeX viewer, and SQLite history.

## Environment Variables (Optional in Hugging Face Space Secrets)
- `FORGE_API_SECRET` — Secret key protecting `POST /api/tailor-resume`
- `GEMINI_API_KEY` or `GROQ_API_KEY` — Optional LLM key (falls back to built-in deterministic ATS engine if unset)
