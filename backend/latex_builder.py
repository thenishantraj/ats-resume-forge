"""
Safe LaTeX sanitization, marker-based block injection, and PDF compilation.
"""
import os
import re
import shutil
import subprocess
import tempfile
from typing import Dict, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_PATH = os.path.join(BASE_DIR, "templates", "base_resume.tex")
BIN_TECTONIC = os.path.join(BASE_DIR, "bin", "tectonic.exe")
PDF_OUTPUT_DIR = os.path.join(BASE_DIR, "data", "pdfs")

LATEX_SPECIAL_CHARS = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def escape_latex(text: str) -> str:
    """Escape special LaTeX characters in plain text without breaking intended text."""
    if not text:
        return ""
    # Normalize any accidental raw LaTeX escapes first
    cleaned = str(text).strip()
    # Replace Rank #279 if it ever appears, enforcing percentile framing
    cleaned = re.sub(r"All-India\s+Rank\s*#?\s*279", "Top 1% (99+ percentile)", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"#\s*279", "Top 1% (99+ percentile)", cleaned, flags=re.IGNORECASE)
    # Remove C++ if accidentally mentioned
    cleaned = re.sub(r"(?<![A-Za-z0-9])C\+\+(?![A-Za-z0-9])", "Python", cleaned)
    # Remove specific AI model/vendor names, keeping generic LLM terminology
    cleaned = re.sub(r"\s*\(?\s*langchain-google-genai\s*\)?", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*\(?\s*google-genai\s*\)?", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bGoogle\s+Gemini\s+API\b", "LLM APIs", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bGoogle\s+Gemini\s*\([^)]*\)", "LLMs", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(Google\s+)?Gemini(\s+API|\s+2\.5\s+Flash|\s+Pro)?\b", "LLM", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(ChatGPT|OpenAI|GPT-4o?|Claude|Llama(?:\s*3\.3)?)\b", "LLM", cleaned, flags=re.IGNORECASE)

    out = []
    for ch in cleaned:
        out.append(LATEX_SPECIAL_CHARS.get(ch, ch))
    return "".join(out)


def highlight_keywords_latex(text: str, keywords: List[str]) -> str:
    """Escape LaTeX and bold key technical terms safely."""
    escaped = escape_latex(text)
    if not keywords:
        return escaped

    # Sort longest first to avoid partial overlaps
    sorted_kws = sorted({k.strip() for k in keywords if len(k.strip()) >= 2}, key=len, reverse=True)
    for kw in sorted_kws[:12]:
        esc_kw = escape_latex(kw)
        if not esc_kw:
            continue
        pattern = re.compile(rf"(?<!\\textbf\{{)\b({re.escape(esc_kw)})\b", re.IGNORECASE)
        escaped, n = pattern.subn(r"\\textbf{\1}", escaped, count=1)
    return escaped


def format_summary_block(summary: str, keywords: List[str]) -> str:
    return highlight_keywords_latex(summary, keywords)


def format_skills_block(skills_dict: Dict[str, List[str]]) -> str:
    lines = []
    for label, items in skills_dict.items():
        if not items:
            continue
        esc_label = escape_latex(label)
        esc_items = ", ".join(escape_latex(x) for x in items)
        lines.append(rf"  \item\small{{\textbf{{{esc_label}:}} {esc_items}}}")
    return "\n".join(lines)


def format_projects_block(projects: List[Dict], keywords: List[str], max_bullets: int = 3) -> str:
    blocks = []
    for idx, proj in enumerate(projects[:4]):
        name = escape_latex(proj.get("name", "Project"))
        github_url = proj.get("github_url", "").strip()
        live_url = proj.get("live_url", "").strip()

        link_parts = []
        if github_url:
            link_parts.append(rf"\href{{{github_url}}}{{\underline{{GitHub}}}}")
        if live_url:
            link_parts.append(rf"\href{{{live_url}}}{{\underline{{Live Demo}}}}")
        links_tex = r" \;$|$\; ".join(link_parts) if link_parts else r"\href{https://github.com/thenishantraj}{\underline{GitHub}}"

        tech_stack = ", ".join(escape_latex(t) for t in proj.get("tech_stack", [])[:7])
        bullets = proj.get("bullets", [])[:max_bullets]

        item_lines = "\n".join(
            rf"      \resumeItem{{{highlight_keywords_latex(b, keywords)}}}" for b in bullets
        )
        block = (
            f"  \\resumeProject\n"
            f"    {{{name}}}\n"
            f"    {{{links_tex}}}\n"
            f"    {{{tech_stack}}}\\vspace{{3pt}}\n"
            f"    \\resumeItemListStart\n"
            f"{item_lines}\n"
            f"    \\resumeItemListEnd"
        )
        if idx < len(projects[:4]) - 1:
            block += "\n  \\vspace{3pt}"
        blocks.append(block)
    return "\n\n".join(blocks)


def format_certifications_block(certs: List[Dict[str, str]], max_certs: int = 3) -> str:
    lines = []
    for c in certs[:max_certs]:
        label = escape_latex(c.get("label", "Achievement"))
        detail = escape_latex(c.get("detail", ""))
        lines.append(rf"  \item\small{{\textbf{{{label}:}} {detail}}}")
    return "\n".join(lines)


def apply_compact_spacing(tex_content: str) -> str:
    """Tighten vertical spacing slightly if a compiled PDF exceeds 1 page."""
    compact = tex_content.replace(r"\addtolength{\topmargin}{-0.6in}", r"\addtolength{\topmargin}{-0.68in}")
    compact = compact.replace(r"\addtolength{\textheight}{1.2in}", r"\addtolength{\textheight}{1.35in}")
    compact = compact.replace(r"\vspace{-8pt}", r"\vspace{-10pt}")
    return compact


def get_pdf_page_count(pdf_filename: str) -> int:
    try:
        from pypdf import PdfReader
        pdf_path = os.path.join(PDF_OUTPUT_DIR, os.path.basename(pdf_filename))
        if not os.path.isfile(pdf_path):
            return 0
        reader = PdfReader(pdf_path)
        return len(reader.pages)
    except Exception:
        return 1


def inject_blocks_into_template(
    summary_tex: str,
    skills_tex: str,
    projects_tex: str,
    certs_tex: str,
) -> str:
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        tpl = f.read()

    replacements = [
        ("SUMMARY", summary_tex),
        ("SKILLS", skills_tex),
        ("PROJECTS", projects_tex),
        ("CERTIFICATIONS", certs_tex),
    ]
    for marker, content in replacements:
        pattern = re.compile(
            rf"(%\s*START_{marker}\s*\n)(.*?)(\n\s*%\s*END_{marker})",
            re.DOTALL,
        )
        if not pattern.search(tpl):
            raise ValueError(f"Template missing marker pair for {marker}")
        tpl = pattern.sub(lambda m: f"{m.group(1)}{content}{m.group(3)}", tpl, count=1)
    return tpl


def find_latex_compiler() -> Tuple[Optional[str], Optional[str]]:
    """Return (compiler_type, executable_path) for tectonic or pdflatex."""
    tectonic_path = shutil.which("tectonic") or (BIN_TECTONIC if os.path.isfile(BIN_TECTONIC) else None)
    if tectonic_path:
        return ("tectonic", tectonic_path)
    pdflatex_path = shutil.which("pdflatex")
    if pdflatex_path:
        return ("pdflatex", pdflatex_path)
    return (None, None)


def compile_tex_to_pdf(tex_content: str, output_filename: str) -> Tuple[bool, Optional[str], str]:
    """
    Compile LaTeX source into PDF inside ATS_Resume_Forge/data/pdfs/.
    Returns (success, pdf_filename, log_message).
    """
    os.makedirs(PDF_OUTPUT_DIR, exist_ok=True)
    compiler_type, compiler_exe = find_latex_compiler()
    if not compiler_exe:
        return (
            False,
            None,
            "No LaTeX compiler (tectonic or pdflatex) found. Run scripts/download_tectonic.py or use Download .tex.",
        )

    with tempfile.TemporaryDirectory() as tmpdir:
        tex_path = os.path.join(tmpdir, "resume.tex")
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(tex_content)

        if compiler_type == "tectonic":
            cmd = [compiler_exe, "-X", "compile", tex_path, "--outdir", tmpdir]
        else:
            cmd = [compiler_exe, "-interaction=nonstopmode", "-output-directory", tmpdir, tex_path]

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=240,
            )
            compiled_pdf = os.path.join(tmpdir, "resume.pdf")
            if proc.returncode == 0 and os.path.isfile(compiled_pdf):
                dest_pdf = os.path.join(PDF_OUTPUT_DIR, output_filename)
                shutil.copy2(compiled_pdf, dest_pdf)
                return (True, output_filename, "Compiled successfully")
            err = (proc.stderr or proc.stdout or "Compilation failed")[-1000:]
            return (False, None, err)
        except Exception as exc:
            return (False, None, str(exc))
