"""
FastAPI backend for ATS Resume Tailor & Compiler Web Application.
"""
import os
import re
import time
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from pydantic import BaseModel

from .ats_engine import compute_ats_match, load_master_profile, tailor_resume_content
from .database import delete_history_item, get_history_item, init_db, list_history, save_history
from .latex_builder import (
    PDF_OUTPUT_DIR,
    apply_compact_spacing,
    compile_tex_to_pdf,
    find_latex_compiler,
    format_certifications_block,
    format_projects_block,
    format_skills_block,
    format_summary_block,
    get_pdf_page_count,
    inject_blocks_into_template,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

app = FastAPI(title="ATS Resume Forge", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    os.makedirs(PDF_OUTPUT_DIR, exist_ok=True)


class TailorRequest(BaseModel):
    job_description: str
    company: str = "Target Company"
    role: str = "Software Engineer"
    template_style: str = "backend"
    provider: str = "auto"


class TailorResumeAPIRequest(BaseModel):
    job_title: str
    company: str = "Target Company"
    job_description: str
    api_secret: str = ""


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    index_path = os.path.join(BASE_DIR, "frontend", "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/api/health")
def health_check():
    compiler_type, compiler_exe = find_latex_compiler()
    profile = load_master_profile()
    return {
        "status": "ok",
        "compiler": compiler_type,
        "compiler_path": compiler_exe,
        "env_gemini_configured": bool(os.getenv("GEMINI_API_KEY")),
        "env_groq_configured": bool(os.getenv("GROQ_API_KEY")),
        "projects_loaded": len(profile.get("projects", [])),
        "certificates_loaded": len(profile.get("certificates", [])),
    }


@app.post("/api/tailor")
async def tailor_and_compile(
    req: TailorRequest,
    x_gemini_api_key: Optional[str] = Header(default=None),
    x_groq_api_key: Optional[str] = Header(default=None),
):
    if not req.job_description or len(req.job_description.strip()) < 15:
        raise HTTPException(status_code=400, detail="Please paste a valid Job Description (at least 15 characters).")

    tailored = await tailor_resume_content(
        jd_text=req.job_description,
        company=req.company,
        role=req.role,
        template_style=req.template_style,
        gemini_key=x_gemini_api_key,
        groq_key=x_groq_api_key,
        provider=req.provider,
    )

    jd_keywords = tailored["jd_keywords"]
    summary_tex = format_summary_block(tailored["summary"], jd_keywords)
    skills_tex = format_skills_block(tailored["skills"])
    projects_tex = format_projects_block(tailored["projects"], jd_keywords, max_bullets=3)
    certs_tex = format_certifications_block(tailored["certifications"], max_certs=3)

    final_tex = inject_blocks_into_template(summary_tex, skills_tex, projects_tex, certs_tex)

    safe_company = re.sub(r"[^A-Za-z0-9_-]+", "_", (req.company or "Company").strip())[:25]
    safe_role = re.sub(r"[^A-Za-z0-9_-]+", "_", (req.role or "Role").strip())[:25]
    pdf_filename = f"Nishant_Raj_{safe_company}_{safe_role}_{int(time.time())}.pdf"

    compiled, saved_pdf, compile_log = compile_tex_to_pdf(final_tex, pdf_filename)
    page_count = get_pdf_page_count(saved_pdf) if compiled and saved_pdf else 0

    # Programmatic 1-Page Auto-Fit Check: if > 1 page, run compact fallback pass & recompile
    if compiled and page_count > 1:
        compact_projects_tex = format_projects_block(tailored["projects"], jd_keywords, max_bullets=2)
        compact_certs_tex = format_certifications_block(tailored["certifications"], max_certs=3)
        final_tex = apply_compact_spacing(
            inject_blocks_into_template(summary_tex, skills_tex, compact_projects_tex, compact_certs_tex)
        )
        compiled, saved_pdf, compile_log = compile_tex_to_pdf(final_tex, pdf_filename)
        page_count = get_pdf_page_count(saved_pdf) if compiled and saved_pdf else 0

    after_score, matched_kws, missing_kws = compute_ats_match(final_tex, jd_keywords)
    compile_status = "compiled" if compiled else "tex_only"

    selected_names = [p.get("name", "") for p in tailored["projects"]]
    history_id = save_history(
        {
            "company": req.company.strip() or "Target Company",
            "role": req.role.strip() or "Software Engineer",
            "template_style": req.template_style,
            "before_score": tailored["before_score"],
            "after_score": after_score,
            "matched_keywords": matched_kws,
            "missing_keywords": missing_kws,
            "selected_projects": selected_names,
            "tex_content": final_tex,
            "pdf_filename": saved_pdf,
            "compile_status": compile_status,
            "llm_used": tailored["llm_used"],
        }
    )

    return {
        "id": history_id,
        "company": req.company,
        "role": req.role,
        "before_score": tailored["before_score"],
        "after_score": after_score,
        "matched_keywords": matched_kws,
        "missing_keywords": missing_kws,
        "selected_projects": selected_names,
        "tex_content": final_tex,
        "pdf_filename": saved_pdf,
        "pdf_url": f"/api/pdf/{saved_pdf}" if saved_pdf else None,
        "compile_status": compile_status,
        "compile_log": compile_log,
        "llm_used": tailored["llm_used"],
    }


@app.post("/api/tailor-resume")
async def tailor_resume_pdf_api(req: TailorResumeAPIRequest):
    """
    Cloud API endpoint for Job Sniper / Frontend Dashboard.
    Validates api_secret against FORGE_API_SECRET and returns compiled 1-page PDF.
    """
    expected_secret = os.getenv("FORGE_API_SECRET", "").strip()
    if expected_secret and req.api_secret != expected_secret:
        raise HTTPException(status_code=401, detail="Invalid api_secret")

    if not req.job_description or len(req.job_description.strip()) < 15:
        raise HTTPException(status_code=400, detail="job_description must be at least 15 characters.")

    combined_l = f"{req.job_title} {req.job_description}".lower()
    if any(k in combined_l for k in ("security", "infosec", "soc ", "zero trust", "iam")):
        style = "infosec"
    elif any(k in combined_l for k in ("ai", "ml", "machine learning", "data scientist", "rag", "llm", "genai")):
        style = "aiml"
    else:
        style = "backend"

    tailored = await tailor_resume_content(
        jd_text=req.job_description,
        company=req.company,
        role=req.job_title,
        template_style=style,
        provider="auto",
    )

    jd_keywords = tailored["jd_keywords"]
    summary_tex = format_summary_block(tailored["summary"], jd_keywords)
    skills_tex = format_skills_block(tailored["skills"])
    projects_tex = format_projects_block(tailored["projects"], jd_keywords, max_bullets=3)
    certs_tex = format_certifications_block(tailored["certifications"], max_certs=3)

    final_tex = inject_blocks_into_template(summary_tex, skills_tex, projects_tex, certs_tex)

    safe_company = re.sub(r"[^A-Za-z0-9_-]+", "_", (req.company or "Company").strip())[:25] or "Company"
    safe_role = re.sub(r"[^A-Za-z0-9_-]+", "_", (req.job_title or "Role").strip())[:25] or "Role"
    download_name = f"Nishant_Raj_{safe_company}_{safe_role}.pdf"
    disk_filename = f"Nishant_Raj_{safe_company}_{safe_role}_{int(time.time())}.pdf"

    compiled, saved_pdf, compile_log = compile_tex_to_pdf(final_tex, disk_filename)
    page_count = get_pdf_page_count(saved_pdf) if compiled and saved_pdf else 0

    if compiled and page_count > 1:
        compact_projects_tex = format_projects_block(tailored["projects"], jd_keywords, max_bullets=2)
        compact_certs_tex = format_certifications_block(tailored["certifications"], max_certs=3)
        final_tex = apply_compact_spacing(
            inject_blocks_into_template(summary_tex, skills_tex, compact_projects_tex, compact_certs_tex)
        )
        compiled, saved_pdf, compile_log = compile_tex_to_pdf(final_tex, disk_filename)

    if not compiled or not saved_pdf:
        raise HTTPException(status_code=500, detail=f"PDF compilation failed: {compile_log}")

    pdf_path = os.path.join(PDF_OUTPUT_DIR, os.path.basename(saved_pdf))
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=download_name,
        headers={"Content-Disposition": f'attachment; filename="{download_name}"'},
    )


@app.get("/api/history")
def get_history():
    return {"items": list_history(limit=30)}


@app.get("/api/history/{item_id}")
def get_history_detail(item_id: int):
    item = get_history_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="History item not found")
    item["pdf_url"] = f"/api/pdf/{item['pdf_filename']}" if item.get("pdf_filename") else None
    return item


@app.delete("/api/history/{item_id}")
def remove_history_item(item_id: int):
    deleted = delete_history_item(item_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="History item not found")
    return {"deleted": True}


@app.get("/api/pdf/{filename}")
def serve_pdf(filename: str):
    safe_name = os.path.basename(filename)
    path = os.path.join(PDF_OUTPUT_DIR, safe_name)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="PDF file not found")
    return FileResponse(
        path,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{safe_name}"'},
    )


@app.get("/api/download-tex/{item_id}")
def download_tex(item_id: int):
    item = get_history_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="History item not found")
    safe_company = re.sub(r"[^A-Za-z0-9_-]+", "_", item["company"])[:25]
    filename = f"Nishant_Raj_{safe_company}.tex"
    return Response(
        content=item["tex_content"],
        media_type="application/x-tex",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
