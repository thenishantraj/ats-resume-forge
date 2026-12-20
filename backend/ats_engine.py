"""
ATS Keyword Analysis, Relevance Selection (LLM + Deterministic Fallback),
and Strict Profile Guardrails for Nishant Raj.
"""
import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple

import httpx

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE_ROOT = os.path.dirname(BASE_DIR)
VAULT_PROFILE_PATH = os.path.join(WORKSPACE_ROOT, "Organized_Career_Vault", "master_profile.json")
LOCAL_PROFILE_PATH = os.path.join(BASE_DIR, "data", "master_profile.json")
BASE_TEMPLATE_PATH = os.path.join(BASE_DIR, "templates", "base_resume.tex")

# Curated technical & domain keyword dictionary for accurate ATS scoring
TECH_KEYWORDS = [
    "python", "java", "kotlin", "sql", "javascript", "typescript", "html", "css",
    "fastapi", "django", "django rest framework", "drf", "flask", "express", "node.js",
    "react", "streamlit", "tailwind", "android", "camerax", "ml kit", "retrofit",
    "postgresql", "mongodb", "mysql", "sqlite", "sqlalchemy", "redis", "chromadb", "faiss",
    "aws", "ec2", "s3", "docker", "docker compose", "nginx", "gunicorn", "ci/cd", "github actions",
    "git", "github", "rest", "restful", "microservices", "api", "oop", "dsa", "dbms", "system design",
    "agile", "jwt", "bcrypt", "rbac", "oauth", "zero trust", "ztca", "iam", "soc", "cybersecurity",
    "machine learning", "deep learning", "nlp", "rag", "retrieval-augmented generation",
    "langchain", "crewai", "multi-agent", "llm", "llms", "prompt engineering", "vector database",
    "huggingface", "transformers",
    "scikit-learn", "tensorflow", "keras", "xgboost", "lightgbm", "isolation forest",
    "tf-idf", "cosine similarity", "plotly",
    "matplotlib", "seaborn", "scipy", "anomaly detection", "fraud detection", "eda",
    "data science", "data analysis", "generative ai", "explainable ai", "xai", "linux",
    "rest api", "unit testing", "pytest", "scrum", "etl", "data pipeline",
    "power bi", "excel", "troubleshooting", "technical support", "kubernetes"
]

PROJECT_LINKS = {
    "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)": {
        "github_url": "https://github.com/thenishantraj/job-sniper-agent",
        "live_url": "https://nishant-job-portal.netlify.app/",
    },
    "ATS_Resume_Forge": {
        "github_url": "https://github.com/thenishantraj/ats-resume-forge",
        "live_url": "https://ats-resume-forge.onrender.com/",
    },
    "job-sniper-agent": {
        "github_url": "https://github.com/thenishantraj/job-sniper-agent",
        "live_url": "https://nishant-job-portal.netlify.app/",
    },
    "lifeops-ai-v2": {
        "github_url": "https://github.com/thenishantraj/lifeops-ai-v2",
        "live_url": "https://lifeops-ai-v2.streamlit.app/",
    },
    "voyage-ai-v2": {
        "github_url": "https://github.com/thenishantraj/voyage-ai-v2",
        "live_url": "https://voyage-ai-v2-thenishantraj.streamlit.app/",
    },
    "fraudlens-ai": {
        "github_url": "https://github.com/thenishantraj/fraudlens-ai",
        "live_url": "https://fraudlens-ai-vectorx.streamlit.app/",
    },
    "IntellectPDF": {
        "github_url": "https://github.com/thenishantraj/IntellectPDF",
        "live_url": "https://intellectpdf-iitp.streamlit.app/",
    },
    "Sanchari": {
        "github_url": "https://github.com/thenishantraj/Sanchari",
        "live_url": "https://sanchari-thenishantraj.netlify.app/",
    },
    "MediChateX": {
        "github_url": "https://github.com/thenishantraj/MediChateX",
        "live_url": "https://medichatex.streamlit.app/",
    },
    "Automated-attendance-management-system": {
        "github_url": "https://github.com/thenishantraj/Automated-Attendance-Management-System",
        "live_url": "",
    },
    "PaisaFlux": {
        "github_url": "https://github.com/thenishantraj/PaisaFlux",
        "live_url": "https://paisaflux.netlify.app/",
    },
    "PrepEngine_AI": {
        "github_url": "https://github.com/thenishantraj/PrepEngine_AI",
        "live_url": "https://prepengine.streamlit.app/",
    },
}


def load_master_profile() -> Dict[str, Any]:
    path = VAULT_PROFILE_PATH if os.path.isfile(VAULT_PROFILE_PATH) else LOCAL_PROFILE_PATH
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_jd_keywords(jd_text: str, role: str = "") -> List[str]:
    combined = f"{role} {jd_text}".lower()
    found = []
    for kw in TECH_KEYWORDS:
        pattern = re.compile(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", re.IGNORECASE)
        if pattern.search(combined):
            found.append(kw)
    # Deduplicate while preserving order
    seen = set()
    unique = []
    for k in found:
        if k not in seen:
            seen.add(k)
            unique.append(k)
    return unique


def compute_ats_match(text_to_check: str, jd_keywords: List[str]) -> Tuple[int, List[str], List[str]]:
    if not jd_keywords:
        return (88, [], [])
    lower_txt = text_to_check.lower()
    matched = []
    missing = []
    for kw in jd_keywords:
        pattern = re.compile(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", re.IGNORECASE)
        if pattern.search(lower_txt):
            matched.append(kw)
        else:
            missing.append(kw)
    score = round((len(matched) / len(jd_keywords)) * 100)
    return (score, matched, missing)


def get_base_resume_text() -> str:
    if os.path.isfile(BASE_TEMPLATE_PATH):
        with open(BASE_TEMPLATE_PATH, "r", encoding="utf-8") as f:
            return f.read()
    return ""


PROJECT_TITLE_MAP = {
    "Automated-attendance-management-system": "Automated Attendance Management System",
    "IntellectPDF": "IntellectPDF",
    "lifeopsai-v2": "LifeOps AI v2.0",
    "fraudlens-ai": "FraudLens AI",
    "PrepEngine_AI": "PrepEngine AI",
    "voyageai": "VoyageAI",
    "Sanchari": "Sanchari",
    "cs-messaging-app": "CS Messaging App",
    "MediChateX": "MediChateX",
    "Credit-Card-Fraud-Detection": "Credit Card Fraud Detection",
    "Amazon-Sales-Analysis": "Amazon Sales Analysis",
    "SaarthiAI": "SaarthiAI",
    "AuralMindeX": "AuralMindeX",
    "SkyDraw": "SkyDraw",
    "FarmFusion-AI": "FarmFusion AI",
    "PaisaFlux": "PaisaFlux",
    "Tic-Tac-Toe": "Tic-Tac-Toe",
}

ALLOWED_PROJECTS = {
    "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)",
    "ATS_Resume_Forge",
    "Automated-attendance-management-system",
    "fraudlens-ai",
    "IntellectPDF",
    "lifeops-ai-v2",
    "voyage-ai-v2",
    "MediChateX",
    "Sanchari",
}

ALLOWED_TITLES_LOWER = {
    "job_portal_ui & job_sniper_agent (autonomous career ecosystem)": "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)",
    "job portal ui & job sniper agent": "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)",
    "job sniper agent": "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)",
    "job portal ui": "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)",
    "ats_resume_forge": "ATS_Resume_Forge",
    "ats resume forge": "ATS_Resume_Forge",
    "lifeops ai v2.0": "lifeops-ai-v2",
    "lifeops ai": "lifeops-ai-v2",
    "lifeops-ai-v2": "lifeops-ai-v2",
    "fraudlens ai": "fraudlens-ai",
    "fraudlens-ai": "fraudlens-ai",
    "intellectpdf": "IntellectPDF",
    "voyageai": "voyage-ai-v2",
    "voyage-ai-v2": "voyage-ai-v2",
    "medichatex": "MediChateX",
    "automated attendance management system": "Automated-attendance-management-system",
    "automated-attendance-management-system": "Automated-attendance-management-system",
    "sanchari": "Sanchari",
}

EXCLUDED_TECH_ALWAYS = {"c++"}
EXCLUDED_TECH_NON_DATA = {"c++", "pandas", "numpy"}

VERIFIED_SKILL_MAP = {
    "python": ("Languages", "Python"),
    "java": ("Languages", "Java"),
    "sql": ("Languages", "SQL"),
    "javascript": ("Languages", "JavaScript"),
    "typescript": ("Languages", "TypeScript"),
    "kotlin": ("Languages", "Kotlin"),
    "html": ("Languages", "HTML5"),
    "css": ("Languages", "CSS3"),
    "fastapi": ("Backend & Web Frameworks", "FastAPI"),
    "django": ("Backend & Web Frameworks", "Django"),
    "django rest framework": ("Backend & Web Frameworks", "Django REST Framework (DRF)"),
    "drf": ("Backend & Web Frameworks", "Django REST Framework (DRF)"),
    "flask": ("Backend & Web Frameworks", "Flask"),
    "express": ("Backend & Web Frameworks", "Express 5"),
    "node.js": ("Backend & Web Frameworks", "Node.js"),
    "react": ("Backend & Web Frameworks", "React"),
    "streamlit": ("Backend & Web Frameworks", "Streamlit"),
    "tailwind": ("Backend & Web Frameworks", "Tailwind CSS"),
    "rest": ("Security & Architecture", "RESTful APIs"),
    "restful": ("Security & Architecture", "RESTful APIs"),
    "rest api": ("Security & Architecture", "REST APIs"),
    "microservices": ("Security & Architecture", "Microservices"),
    "postgresql": ("Databases & Infrastructure", "PostgreSQL"),
    "mongodb": ("Databases & Infrastructure", "MongoDB"),
    "mysql": ("Databases & Infrastructure", "MySQL"),
    "sqlite": ("Databases & Infrastructure", "SQLite"),
    "sqlalchemy": ("Databases & Infrastructure", "SQLAlchemy"),
    "redis": ("Databases & Infrastructure", "Redis"),
    "chromadb": ("Databases & Infrastructure", "ChromaDB"),
    "faiss": ("AI & Data Science", "FAISS"),
    "vector database": ("AI & Data Science", "Vector Databases (FAISS/ChromaDB)"),
    "aws": ("Databases & Infrastructure", "AWS (EC2, S3)"),
    "ec2": ("Databases & Infrastructure", "AWS EC2"),
    "s3": ("Databases & Infrastructure", "AWS S3"),
    "docker": ("Databases & Infrastructure", "Docker"),
    "docker compose": ("Databases & Infrastructure", "Docker Compose"),
    "kubernetes": ("Databases & Infrastructure", "Kubernetes Fundamentals"),
    "nginx": ("Databases & Infrastructure", "NGINX"),
    "gunicorn": ("Databases & Infrastructure", "Gunicorn"),
    "ci/cd": ("Databases & Infrastructure", "CI/CD"),
    "github actions": ("Databases & Infrastructure", "GitHub Actions"),
    "git": ("Databases & Infrastructure", "Git"),
    "github": ("Databases & Infrastructure", "GitHub"),
    "linux": ("Databases & Infrastructure", "Linux"),
    "agile": ("Core CS", "Agile / Scrum"),
    "scrum": ("Core CS", "Scrum"),
    "unit testing": ("Core CS", "Unit Testing"),
    "pytest": ("Core CS", "Pytest"),
    "dsa": ("Core CS", "Data Structures & Algorithms (DSA)"),
    "oop": ("Core CS", "Object-Oriented Programming (OOP)"),
    "dbms": ("Core CS", "DBMS"),
    "system design": ("Core CS", "System Design"),
    "jwt": ("Security & Architecture", "JWT Authentication"),
    "bcrypt": ("Security & Architecture", "bcrypt"),
    "rbac": ("Security & Architecture", "Role-Based Access Control (RBAC)"),
    "oauth": ("Security & Architecture", "OAuth 2.0"),
    "zero trust": ("Security & Architecture", "Zero Trust Cloud Security (ZTCA)"),
    "ztca": ("Security & Architecture", "Zscaler ZTCA"),
    "rag": ("AI & Data Science", "RAG (Retrieval-Augmented Generation)"),
    "retrieval-augmented generation": ("AI & Data Science", "Retrieval-Augmented Generation (RAG)"),
    "langchain": ("AI & Data Science", "LangChain"),
    "crewai": ("AI & Data Science", "CrewAI"),
    "multi-agent": ("AI & Data Science", "Multi-Agent Systems"),
    "llm": ("AI & Data Science", "LLMs"),
    "llms": ("AI & Data Science", "LLMs"),
    "generative ai": ("AI & Data Science", "Generative AI"),
    "prompt engineering": ("AI & Data Science", "Prompt Engineering"),
    "nlp": ("AI & Data Science", "NLP"),
    "huggingface": ("AI & Data Science", "HuggingFace"),
    "transformers": ("AI & Data Science", "Transformers"),
    "machine learning": ("AI & Data Science", "Machine Learning"),
    "deep learning": ("AI & Data Science", "Deep Learning"),
    "scikit-learn": ("AI & Data Science", "Scikit-learn"),
    "tensorflow": ("AI & Data Science", "TensorFlow"),
    "keras": ("AI & Data Science", "Keras"),
    "xgboost": ("AI & Data Science", "XGBoost"),
    "isolation forest": ("AI & Data Science", "Isolation Forest"),
    "anomaly detection": ("AI & Data Science", "Anomaly Detection"),
    "tf-idf": ("AI & Data Science", "TF-IDF"),
    "cosine similarity": ("AI & Data Science", "Cosine Similarity"),
    "pandas": ("AI & Data Science", "Pandas"),
    "numpy": ("AI & Data Science", "NumPy"),
    "plotly": ("AI & Data Science", "Plotly"),
    "matplotlib": ("AI & Data Science", "Matplotlib"),
    "seaborn": ("AI & Data Science", "Seaborn"),
    "eda": ("AI & Data Science", "Exploratory Data Analysis (EDA)"),
    "data science": ("AI & Data Science", "Data Science"),
    "data analysis": ("AI & Data Science", "Data Analysis"),
    "etl": ("Databases & Infrastructure", "ETL Pipelines"),
    "data pipeline": ("Databases & Infrastructure", "Data Pipelines"),
    "power bi": ("AI & Data Science", "Power BI"),
    "excel": ("AI & Data Science", "Excel"),
    "troubleshooting": ("Security & Architecture", "Technical Troubleshooting"),
    "technical support": ("Security & Architecture", "Technical Support"),
}


def sanitize_llm_brands(text: str) -> str:
    """Replace specific LLM vendor/model names with generic LLM terminology."""
    if not text:
        return ""
    cleaned = re.sub(r"\s*\(?\s*langchain-google-genai\s*\)?", "", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*\(?\s*google-genai\s*\)?", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bGoogle\s+Gemini\s+API\b", "LLM APIs", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bGoogle\s+Gemini\s*\([^)]*\)", "LLMs", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(Google\s+)?Gemini(\s+API|\s+2\.5\s+Flash|\s+Pro)?\b", "LLM", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(ChatGPT|OpenAI|GPT-4o?|Claude|Llama(?:\s*3\.3)?)\b", "LLM", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _is_data_or_ai_role(style: str, role: str = "", jd_text: str = "") -> bool:
    s = (style or "").lower()
    if s in ("aiml", "data"):
        return True
    combined = f"{role} {jd_text[:600]}".lower()
    return any(k in combined for k in ("data analyst", "business analyst", "data scientist", "data engineer", "machine learning", "ai/ml", "ai engineer", "analytics"))


def _inject_jd_skills(
    skills: Dict[str, List[str]],
    jd_keywords: List[str],
    allow_data_libs: bool = False,
) -> Dict[str, List[str]]:
    """Dynamically inject and prioritize JD-matched verified skills (capped at 8 per category)."""
    blocked = EXCLUDED_TECH_ALWAYS if allow_data_libs else EXCLUDED_TECH_NON_DATA
    updated: Dict[str, List[str]] = {}
    for cat, items in (skills or {}).items():
        cleaned_items = []
        for x in items:
            cx = sanitize_llm_brands(x)
            if cx and cx.lower() not in blocked:
                cleaned_items.append(cx)
        if cleaned_items:
            updated[cat] = cleaned_items

    for kw in jd_keywords:
        if kw.lower() in blocked:
            continue
        mapped = VERIFIED_SKILL_MAP.get(kw.lower())
        if not mapped:
            continue
        target_cat, display_name = mapped
        if display_name.lower() in blocked:
            continue
        if display_name in ("AWS EC2", "AWS S3") and any(
            "aws (ec2" in x.lower() for items in updated.values() for x in items
        ):
            continue
        if target_cat not in updated:
            updated[target_cat] = []
        existing_lower = [x.lower() for x in updated[target_cat]]
        if display_name.lower() in existing_lower:
            idx = existing_lower.index(display_name.lower())
            item = updated[target_cat].pop(idx)
            updated[target_cat].insert(0, item)
        else:
            updated[target_cat].insert(0, display_name)

    # Keep top 5 categories and cap each category to max 8 concise skills
    final_skills: Dict[str, List[str]] = {}
    for cat, items in list(updated.items())[:5]:
        final_skills[cat] = items[:8]
    return final_skills


def format_project_title(raw_name: str) -> str:
    if raw_name in PROJECT_TITLE_MAP:
        return PROJECT_TITLE_MAP[raw_name]
    cleaned = raw_name.replace("_", " ").replace("-", " ").strip()
    return " ".join(w if w.isupper() else w.capitalize() for w in cleaned.split())


def filter_project_tech_stack(tech_stack: List[str], style: str, allow_data_libs: bool = False) -> List[str]:
    blocked = EXCLUDED_TECH_ALWAYS if allow_data_libs else EXCLUDED_TECH_NON_DATA
    out = []
    seen = set()
    for t in tech_stack:
        if t.strip().lower() in blocked:
            continue
        cleaned = sanitize_llm_brands(t)
        if cleaned and cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            out.append(cleaned)
    return out


def sanitize_fresher_summary(text: str) -> str:
    """Ensure LLM never fabricates multi-year experience (e.g. '4+ years') on a fresher resume."""
    cleaned = sanitize_llm_brands(text)
    cleaned = re.sub(r"\b[2-9]\+?\s*years?\s+of\s+(?:hands-on\s+|industry\s+|professional\s+)?experience\b", "hands-on project and internship experience", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bwith\s+[2-9]\+?\s*years?\b", "with hands-on", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _deduplicate_skills(skills: Dict[str, List[str]]) -> Dict[str, List[str]]:
    """Ensure zero duplicate skill strings across all categories (anti-stuffing ATS safeguard)."""
    seen = set()
    deduped: Dict[str, List[str]] = {}
    for cat, items in (skills or {}).items():
        clean_list: List[str] = []
        for item in items:
            norm = re.sub(r"\s+", " ", str(item)).strip()
            key = norm.lower()
            if norm and key not in seen:
                seen.add(key)
                clean_list.append(norm)
        if clean_list:
            deduped[cat] = clean_list[:8]
    return deduped


def _adapt_project_bullets(
    base_bullets: List[str],
    tech_stack: List[str],
    jd_keywords: List[str],
    role: str = "",
    project_idx: int = 0,
) -> List[str]:
    """Ensure 3 crisp bullets per project and weave varied, properly-cased JD keywords naturally."""
    bullets = [sanitize_llm_brands(b) for b in (base_bullets or [])[:3] if b.strip()]
    if not bullets:
        return []

    combined_text = " ".join(bullets).lower()
    verified_pool = {t.lower() for t in tech_stack} | {
        "python", "sql", "postgresql", "rest", "restful", "api", "docker", "ci/cd",
        "git", "aws", "agile", "unit testing", "microservices", "troubleshooting", "excel",
    }
    display_map = {
        "python": "Python", "sql": "SQL", "postgresql": "PostgreSQL", "rest": "REST",
        "restful": "RESTful APIs", "api": "APIs", "docker": "Docker", "ci/cd": "CI/CD",
        "git": "Git", "aws": "AWS", "agile": "Agile", "unit testing": "Unit Testing",
        "microservices": "Microservices", "troubleshooting": "Troubleshooting", "excel": "Excel",
    }
    candidates = [
        display_map.get(kw.lower(), kw.title())
        for kw in jd_keywords
        if kw.lower() in verified_pool and kw.lower() not in combined_text
    ]
    # Pick a slightly different slice per project so bullets never look identical
    start = (project_idx * 2) % max(1, len(candidates)) if candidates else 0
    picked = (candidates[start:start + 2] or candidates[:2])

    if picked and len(bullets) >= 3:
        terms_str = " and ".join(picked) if len(picked) == 2 else picked[0]
        templates = [
            f", supporting production {terms_str} workflows.",
            f", incorporating {terms_str} engineering practices.",
            f", streamlining backend operations with {terms_str}.",
        ]
        bullets[2] = bullets[2].rstrip(".") + templates[project_idx % len(templates)]

    return bullets[:3]


def _unique_projects(profile: Dict[str, Any], style: str = "backend") -> List[Dict[str, Any]]:
    """Strictly return ONLY the 6 allowlisted flagship projects."""
    out = []
    for p in profile.get("projects", []):
        pname = p.get("project_name", "")
        if pname in ALLOWED_PROJECTS:
            out.append(p)
    return out


def _deterministic_tailor(
    profile: Dict[str, Any],
    jd_text: str,
    role: str,
    template_style: str,
    jd_keywords: List[str],
) -> Dict[str, Any]:
    """Fallback deterministic selector when no API key is set or LLM call fails."""
    style = (template_style or "backend").lower()

    # Style priority boosts strictly among Nishant's flagship resume projects
    style_boosts = {
        "backend": {
            "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)": 8,
            "Automated-attendance-management-system": 7,
            "ATS_Resume_Forge": 5,
            "Sanchari": 4,
            "IntellectPDF": 3,
            "fraudlens-ai": 2,
            "lifeops-ai-v2": 2,
            "voyage-ai-v2": 1,
            "MediChateX": 1,
        },
        "aiml": {
            "IntellectPDF": 8,
            "fraudlens-ai": 7,
            "lifeops-ai-v2": 6,
            "voyage-ai-v2": 4,
            "MediChateX": 3,
            "ATS_Resume_Forge": 2,
            "Automated-attendance-management-system": 1,
            "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)": 1,
        },
        "data": {
            "fraudlens-ai": 8,
            "IntellectPDF": 7,
            "lifeops-ai-v2": 6,
            "voyage-ai-v2": 4,
            "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)": 2,
            "Automated-attendance-management-system": 1,
        },
        "infosec": {
            "Automated-attendance-management-system": 6,
            "fraudlens-ai": 6,
            "IntellectPDF": 4,
            "ATS_Resume_Forge": 3,
            "lifeops-ai-v2": 3,
            "Sanchari": 2,
        },
        "nontech": {
            "Job_Portal_UI & Job_Sniper_Agent (Autonomous Career Ecosystem)": 6,
            "Sanchari": 5,
            "MediChateX": 4,
            "lifeops-ai-v2": 4,
            "voyage-ai-v2": 3,
        },
        "apprentice": {
            "Automated-attendance-management-system": 6,
            "ATS_Resume_Forge": 5,
            "IntellectPDF": 5,
            "fraudlens-ai": 4,
            "lifeops-ai-v2": 3,
            "Sanchari": 2,
        },
    }
    boost_map = style_boosts.get(style, style_boosts["backend"])

    allow_data = _is_data_or_ai_role(style, role, jd_text)
    if allow_data and style == "backend":
        boost_map = style_boosts["data"]

    scored_projects = []
    for p in _unique_projects(profile, style=style):
        pname = p["project_name"]
        haystack = " ".join(
            [pname, p.get("description", ""), " ".join(p.get("tech_stack", [])), " ".join(p.get("key_features", []))]
        ).lower()
        kw_hits = sum(1 for kw in jd_keywords if kw in haystack)
        score = kw_hits * 3 + boost_map.get(pname, 0)
        scored_projects.append((score, p))

    scored_projects.sort(key=lambda x: x[0], reverse=True)
    top_projects = [x[1] for x in scored_projects[:3]]

    formatted_projects = []
    for p_idx, p in enumerate(top_projects):
        pname = p["project_name"]
        links = PROJECT_LINKS.get(pname, {"github_url": "https://github.com/thenishantraj", "live_url": ""})
        tech_list = filter_project_tech_stack(p.get("tech_stack", []), style, allow_data_libs=allow_data)[:7]
        clean_title = "Job Sniper Agent" if "Job_Portal_UI" in pname else format_project_title(pname)
        formatted_projects.append(
            {
                "name": clean_title,
                "github_url": links["github_url"],
                "live_url": links["live_url"],
                "tech_stack": tech_list,
                "bullets": _adapt_project_bullets(
                    p.get("resume_bullets", []),
                    p.get("tech_stack", []),
                    jd_keywords,
                    role=role,
                    project_idx=p_idx,
                ),
            }
        )

    if style == "aiml":
        summary = (
            "B.Tech CSE (AI-ML) graduate with hands-on experience building production RAG pipelines, "
            "multi-agent systems (CrewAI, LangChain), and anomaly detection models using Python, LLMs, FAISS, and Scikit-learn. "
            "Completed Siemens Data Science Master Virtual Internship (Grade O) and ranked in the Top 1% (99+ percentile) nationally in Naukri Campus Young Turks."
        )
        skills = {
            "Languages": ["Python", "Java", "SQL", "JavaScript"],
            "AI & Data Science": ["RAG", "LangChain", "FAISS", "CrewAI", "LLMs", "Prompt Engineering", "NLP", "Isolation Forest", "Scikit-learn", "TensorFlow", "Keras"],
            "Backend & Web Frameworks": ["FastAPI", "Django REST Framework", "Streamlit", "Plotly"],
            "Databases & Infrastructure": ["PostgreSQL", "MongoDB", "SQLite", "AWS (EC2, S3)", "Docker", "Git", "GitHub", "CI/CD"],
            "Core CS": ["Data Structures & Algorithms (DSA)", "OOP", "DBMS", "System Design Fundamentals"],
        }
        certs = [
            {"label": "AI & Cloud Certifications", "detail": "IBM Machine Learning & Data Analysis with Python, AWS Academy Cloud Architecting & Foundations."},
            {"label": "Naukri Campus Young Turks", "detail": "Ranked in the Top 1% (99+ percentile) nationally out of 500,000+ candidates."},
            {"label": "Internships & Hackathons", "detail": "Siemens Data Science (Grade O), AI-ML Virtual Internship, AWS Cloud; National hackathons at IIT Madras, IIT Bombay, IIT Kharagpur."},
        ]
    elif style == "infosec":
        summary = (
            "B.Tech CSE (AI-ML) graduate with Zscaler Zero Trust Associate (ZTCA) certification and hands-on experience in "
            "secure API development (JWT, bcrypt, RBAC), AWS cloud deployments, and ML-driven anomaly detection. "
            "Completed Zscaler Zero Trust Cloud Security virtual internship and backend SDE internship at Bluestock Fintech; ranked in the Top 1% (99+ percentile) in Naukri Campus Young Turks."
        )
        skills = {
            "Security & Architecture": ["Zero Trust Cloud Security (ZTCA)", "JWT Authentication", "bcrypt", "Role-Based Access Control (RBAC)", "Anomaly Detection"],
            "Backend & Web Frameworks": ["Python", "Java", "SQL", "FastAPI", "Django", "Django REST Framework (DRF)"],
            "AI & Data Science": ["Isolation Forest", "TF-IDF Vectorization", "Cosine Similarity", "Autoencoders", "Scikit-learn"],
            "Databases & Infrastructure": ["PostgreSQL", "MongoDB", "SQLite", "AWS (EC2, S3)", "Docker", "NGINX", "Gunicorn", "Git", "CI/CD"],
            "Core CS": ["Data Structures & Algorithms (DSA)", "Object-Oriented Programming (OOP)", "DBMS", "System Design Fundamentals"],
        }
        certs = [
            {"label": "Security Certifications", "detail": "Zscaler Zero Trust Associate (ZTCA, valid 2025-2028) & Cybersecurity Fundamentals (EDU-102)."},
            {"label": "Zero Trust & Cloud Internships", "detail": "Zscaler Zero Trust Cloud Security Virtual Internship, AWS Academy Cloud Architecting & Foundations."},
            {"label": "Naukri Campus Young Turks", "detail": "Ranked in the Top 1% (99+ percentile) nationally out of 500,000+ candidates."},
        ]
    elif style == "data" or (style == "backend" and any(k in (role or "").lower() for k in ("data analyst", "business analyst", "analytics", "data science"))):
        summary = (
            "Data & Business Analyst and B.Tech CSE (AI-ML) graduate experienced in SQL, Python, PostgreSQL, "
            "statistical anomaly detection, Benford's Law forensics, and interactive visualization (Plotly). "
            "Completed Siemens Data Science Master Virtual Internship (Grade O), Bluestock Fintech SDE Internship, and ranked in the Top 1% (99+ percentile) nationally in Naukri Campus Young Turks."
        )
        skills = {
            "Languages & Querying": ["Python", "SQL", "Java", "JavaScript"],
            "Data Science & Analytics": ["Data Analysis", "Exploratory Data Analysis (EDA)", "Scikit-learn", "Isolation Forest", "Benford's Law Forensics", "Plotly", "Power BI", "Excel"],
            "Databases & Cloud": ["PostgreSQL", "MySQL", "MongoDB", "SQLite", "AWS (EC2, S3)", "Git", "GitHub"],
            "Platforms & APIs": ["FastAPI", "Streamlit", "Django REST Framework (DRF)", "RESTful APIs"],
            "Core Foundations": ["DBMS", "Data Structures & Algorithms (DSA)", "OOP", "Agile / Scrum"],
        }
        certs = [
            {"label": "Data & Analytics Certifications", "detail": "IBM Data Analysis & Machine Learning with Python, Siemens Data Science Master Virtual Internship (Grade O)."},
            {"label": "Naukri Campus Young Turks", "detail": "Ranked in the Top 1% (99+ percentile) nationally out of 500,000+ candidates."},
            {"label": "Cloud & Internships", "detail": "Bluestock Fintech SDE Intern, AWS Academy Cloud Architecting & Foundations; IIT Madras/Bombay/Kharagpur Hackathons."},
        ]
    elif style == "nontech" or (style == "backend" and any(k in (role or "").lower() for k in ("bpo", "non-tech", "non tech", "customer service", "voice", "chat process", "back office", "telecaller"))):
        summary = (
            "Detail-oriented B.Tech graduate with strong verbal and written communication, structured documentation, "
            "MS Excel reporting, and cross-functional team coordination experience across an 8-member Agile team. "
            "Proven problem-solver ranked in the Top 1% (99+ percentile) nationally out of 500,000+ candidates in Naukri Campus Young Turks, ready for Customer Operations, Process Associate, and Service Delivery roles."
        )
        skills = {
            "Operations & Communication": ["Client & Stakeholder Communication", "Process Documentation", "Issue Resolution & Escalation Handling", "SLA Adherence"],
            "Office & Reporting Tools": ["Microsoft Excel", "Google Workspace", "Data Verification & Audit", "MIS Reporting"],
            "Analytical & Technical Literacy": ["SQL Basics", "Python Basics", "CRM & Ticketing Workflows", "Root Cause Analysis"],
            "Soft Skills & Collaboration": ["Agile Team Collaboration", "Time Management", "Adaptability", "Multitasking"],
        }
        certs = [
            {"label": "National Aptitude Recognition", "detail": "Ranked in the Top 1% (99+ percentile) nationally out of 500,000+ candidates in Naukri Campus Young Turks."},
            {"label": "Industry Exposure", "detail": "Completed structured corporate internship at Bluestock Fintech collaborating within an 8-member cross-functional team."},
            {"label": "Professional Readiness", "detail": "B.Tech CSE (AI-ML) + Diploma CS; experienced in analytical reporting, workflow automation, and client-facing documentation."},
        ]
    elif style == "apprentice" or (style == "backend" and any(k in (role or "").lower() for k in ("apprentice", "trainee", "get", "graduate engineer"))):
        summary = (
            "Motivated B.Tech CSE (AI-ML) and Diploma CS graduate seeking an Apprenticeship / Graduate Trainee role. "
            "Equipped with strong foundations in Python, Java, SQL, RESTful APIs, Cloud (AWS), and Agile teamwork from Bluestock Fintech internship and 6+ AICTE-EduSkills Virtual Internships (AWS, Siemens Grade O, Zscaler, AI-ML). "
            "Ranked in the Top 1% (99+ percentile) nationally in Naukri Campus Young Turks."
        )
        skills = {
            "Core Programming": ["Python", "Java", "SQL", "JavaScript", "HTML5 & CSS3"],
            "Web & Cloud Foundations": ["FastAPI", "Django", "RESTful APIs", "PostgreSQL", "MongoDB", "AWS (EC2, S3)", "Docker", "Git & GitHub"],
            "AI & Data Fundamentals": ["Machine Learning", "Scikit-learn", "RAG / LLMs", "Exploratory Data Analysis", "Streamlit"],
            "Core CS & Teamwork": ["Data Structures & Algorithms (DSA)", "OOP", "DBMS", "Agile / Scrum", "Technical Documentation"],
        }
        certs = [
            {"label": "Virtual Internships", "detail": "AICTE-EduSkills Virtual Internships: AWS Cloud Architecting, Siemens Data Science (Grade O), Zscaler Zero Trust, Google AI-ML."},
            {"label": "Naukri Campus Young Turks", "detail": "Ranked in the Top 1% (99+ percentile) nationally out of 500,000+ candidates."},
            {"label": "Industry Internship", "detail": "Software Development Engineer (SDE) Intern at Bluestock Fintech (Remote, Mar-Apr 2025)."},
        ]
    else:
        role_l = (role or "").lower()
        if any(k in role_l for k in ("support", "service desk", "qa", "tester", "operations", "associate")):
            summary = (
                "Software Engineer and B.Tech CSE (AI-ML) graduate with hands-on experience in SQL, Python, PostgreSQL, REST APIs, "
                "automated testing, and technical troubleshooting across cloud-deployed applications on AWS. "
                "Completed SDE internship at Bluestock Fintech and ranked in the Top 1% (99+ percentile) nationally in Naukri Campus Young Turks."
            )
            skills = {
                "Languages": ["Python", "SQL", "Java", "JavaScript"],
                "Backend & Web Frameworks": ["FastAPI", "Django", "Django REST Framework (DRF)", "Flask", "RESTful APIs"],
                "Databases & Infrastructure": ["PostgreSQL", "MySQL", "MongoDB", "SQLite", "AWS (EC2, S3)", "Docker", "Linux", "Git"],
                "Security & Architecture": ["Technical Troubleshooting", "Unit Testing", "JWT Authentication", "RBAC", "CI/CD"],
                "Core CS": ["DBMS", "Data Structures & Algorithms (DSA)", "OOP", "Agile / Scrum"],
            }
        else:
            summary = (
                "Backend Software Engineer and B.Tech CSE (AI-ML) graduate experienced in building scalable RESTful APIs "
                "with Python, Java, SQL, FastAPI, Django REST Framework, and PostgreSQL, alongside cloud deployments on AWS. "
                "Delivered production backend optimization at Bluestock Fintech and ranked in the Top 1% (99+ percentile) nationally in Naukri Campus Young Turks."
            )
            skills = {
                "Languages": ["Python", "Java", "SQL", "JavaScript"],
                "Backend & Web Frameworks": ["FastAPI", "Django", "Django REST Framework (DRF)", "Flask", "Express 5", "React 18", "Streamlit"],
                "Databases & Infrastructure": ["PostgreSQL", "MongoDB", "MySQL", "SQLite", "SQLAlchemy", "AWS (EC2, S3)", "Docker", "NGINX", "Git", "CI/CD"],
                "Security & Architecture": ["RESTful APIs", "JWT Authentication", "bcrypt", "Role-Based Access Control (RBAC)", "Microservices"],
                "Core CS": ["Data Structures & Algorithms (DSA)", "Object-Oriented Programming (OOP)", "DBMS", "System Design Fundamentals"],
            }
        certs = [
            {"label": "Cloud & Data Certifications", "detail": "AWS Academy Cloud Architecting & Cloud Foundations, IBM Data Analysis & Machine Learning with Python."},
            {"label": "Naukri Campus Young Turks", "detail": "Ranked in the Top 1% (99+ percentile) nationally out of 500,000+ candidates."},
            {"label": "Internships & Hackathons", "detail": "AICTE-EduSkills Virtual Internships (AWS, Siemens Grade O, AI-ML); Hackathons at IIT Madras, IIT Bombay, IIT Kharagpur."},
        ]

    skills = _inject_jd_skills(skills, jd_keywords, allow_data_libs=allow_data)
    skills = _deduplicate_skills(skills)

    return {
        "summary": summary,
        "skills": skills,
        "projects": formatted_projects,
        "certifications": certs,
        "llm_used": "deterministic",
    }


async def _call_gemini(prompt: str, api_key: str) -> Optional[Dict[str, Any]]:
    for model_name in ("gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2},
        }
        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code != 200:
                    continue
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(text)
        except Exception:
            continue
    return None


async def _call_groq(prompt: str, api_key: str) -> Optional[Dict[str, Any]]:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": "You are an expert ATS resume writer. Output strictly valid JSON."},
            {"role": "user", "content": prompt},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2,
    }
    async with httpx.AsyncClient(timeout=45.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code != 200:
            return None
        data = resp.json()
        text = data["choices"][0]["message"]["content"]
        return json.loads(text)


def _build_llm_prompt(
    profile: Dict[str, Any],
    jd_text: str,
    company: str,
    role: str,
    template_style: str,
    jd_keywords: List[str],
) -> str:
    style = (template_style or "backend").lower()
    projects_compact = []
    for p in _unique_projects(profile, style=style):
        pname = p["project_name"]
        links = PROJECT_LINKS.get(pname, {"github_url": "https://github.com/thenishantraj", "live_url": ""})
        projects_compact.append(
            {
                "project_name": format_project_title(pname),
                "github_url": links["github_url"],
                "live_url": links["live_url"],
                "tech_stack": filter_project_tech_stack(p.get("tech_stack", []), style),
                "key_features": p.get("key_features", []),
                "resume_bullets": p.get("resume_bullets", []),
            }
        )

    if style == "aiml":
        style_rule = (
            "TEMPLATE STYLE = AI / ML / GenAI: Summary & Certifications MUST highlight RAG, LangChain, FAISS, CrewAI, "
            "LLMs, IBM Machine Learning, Siemens Data Science Master Virtual Internship (Grade O), and Naukri Campus Young Turks (Top 1%). "
            "Do NOT include Zscaler ZTCA."
        )
    elif style == "data":
        style_rule = (
            "TEMPLATE STYLE = Data Analyst / Data Science: Summary & Certifications MUST highlight SQL, Python, EDA, "
            "Isolation Forest, Benford's Law Forensics, Plotly, Power BI, Excel, and Siemens Data Science Master Virtual Internship (Grade O)."
        )
    elif style == "infosec":
        style_rule = (
            "TEMPLATE STYLE = InfoSec / Cloud: Summary & Certifications MUST highlight Zscaler Zero Trust Associate (ZTCA), "
            "Zero Trust Cloud Security Virtual Internship, JWT/bcrypt/RBAC, AWS Cloud, and ML anomaly detection."
        )
    elif style == "nontech":
        style_rule = (
            "TEMPLATE STYLE = Non-Tech / BPO / Operations: Simplify technical jargon; emphasize Client Communication, "
            "Process Documentation, MS Excel, MIS Reporting, SLA Adherence, 8-member team collaboration, and Top 1% Naukri Young Turks."
        )
    elif style == "apprentice":
        style_rule = (
            "TEMPLATE STYLE = Apprenticeship / Graduate Trainee: Emphasize B.Tech CSE (AI-ML) + Diploma CS foundation, "
            "Bluestock Fintech SDE Internship, 6+ AICTE-EduSkills Virtual Internships, and Top 1% Naukri Young Turks."
        )
    else:
        style_rule = (
            "TEMPLATE STYLE = Backend / SDE: Summary & Certifications MUST highlight Python, Java, SQL, FastAPI, Django REST Framework, "
            "AWS Academy Cloud Architecting, IBM Data Analysis & Machine Learning, and Naukri Campus Young Turks (Top 1%). "
            "Do NOT include Zscaler ZTCA."
        )

    return f"""
You are tailoring Nishant Raj's 1-page ATS resume for:
Company: {company or 'Target Company'}
Role: {role or 'Software / AI Engineer'}
Template Style: {template_style}
Extracted JD Keywords: {', '.join(jd_keywords)}

Job Description:
{jd_text[:4000]}

STRICT ATS & HUMAN-WRITING RULES (DO NOT VIOLATE):
1. NEVER invent fake experience (NEVER write "2+ years", "3+ years", "4+ years", or "5+ years" — Nishant is a 2026 B.Tech Fresher / Entry-Level candidate), fake metrics, or unlearned languages like C++.
2. NEVER mention specific AI model/vendor names (Gemini, ChatGPT, OpenAI, GPT-4, Claude, Llama) anywhere — always write "LLM" or "LLM APIs".
3. NEVER use robotic AI cliché words ("spearheaded", "synergized", "revolutionized", "cutting-edge", "seamlessly", "delved"). Use direct engineering verbs (Built, Engineered, Designed, Automated, Optimized, Integrated, Deployed).
4. {style_rule}
5. Select ONLY the 3 most relevant projects from the provided list, and write **exactly 3 distinct, natural bullets per project** that weave in matching Extracted JD Keywords authentically so the resume fits cleanly on 1 single page without blank space.
6. NEVER repeat the same skill or keyword across multiple skill categories (each skill appears at most once in the Skills section).
7. Select top 3 concise certifications/achievements (max 1 line each). Frame Naukri Campus Young Turks by percentile ("Top 1% (99+ percentile) nationally") — NEVER mention raw rank "#279".
8. Return ONLY valid JSON with this exact schema:
{{
  "summary": "2-3 sentence ATS-optimized summary tailored to the JD (plain text, no markdown)",
  "skills": {{
    "Category Name": ["skill1", "skill2"]
  }},
  "projects": [
    {{
      "name": "Clean Project Title",
      "github_url": "exact github url from input",
      "live_url": "exact live url or empty string",
      "tech_stack": ["tech1", "tech2"],
      "bullets": ["bullet 1", "bullet 2", "bullet 3"]
    }}
  ],
  "certifications": [
    {{
      "label": "Short Bold Label",
      "detail": "Concise detail"
    }}
  ]
}}

Candidate's Real Technical Skills:
{json.dumps(profile.get('technical_skills', {}), indent=2)}

Candidate's Real Projects:
{json.dumps(projects_compact, indent=2)}

Candidate's Internships & Key Certs:
- Bluestock Fintech SDE Intern (Mar-Apr 2025, Django REST Framework, PostgreSQL, AWS EC2, NGINX)
- Zscaler Zero Trust Associate (ZTCA) & Zero Trust Cloud Security Virtual Internship (AICTE-EduSkills)
- AWS Academy Cloud Architecting & Cloud Foundations + AWS Cloud Virtual Internship
- Siemens Data Science Master Virtual Internship (Grade O)
- Google AI-ML Virtual Internship
- IBM Machine Learning & Data Analysis Certificates
- Naukri Campus Young Turks: Top 1% (99+ percentile) nationally out of 500,000+ candidates
- Hackathons: IIT Madras (MOSIP Decode), IIT Bombay (i-Hack), IIT Kharagpur (KDSH)
"""


async def tailor_resume_content(
    jd_text: str,
    company: str,
    role: str,
    template_style: str,
    gemini_key: Optional[str] = None,
    groq_key: Optional[str] = None,
    provider: str = "auto",
) -> Dict[str, Any]:
    profile = load_master_profile()
    jd_keywords = extract_jd_keywords(jd_text, role)
    base_text = get_base_resume_text()
    before_score, _, _ = compute_ats_match(base_text, jd_keywords)

    g_key = (gemini_key or os.getenv("GEMINI_API_KEY") or "").strip()
    q_key = (groq_key or os.getenv("GROQ_API_KEY") or "").strip()

    llm_result = None
    llm_used = "deterministic"

    prompt = _build_llm_prompt(profile, jd_text, company, role, template_style, jd_keywords)

    try:
        if provider == "groq" and q_key:
            llm_result = await _call_groq(prompt, q_key)
            if llm_result:
                llm_used = "groq (llama-3.3-70b)"
        elif provider == "gemini" and g_key:
            llm_result = await _call_gemini(prompt, g_key)
            if llm_result:
                llm_used = "gemini-2.5-flash"
        else:
            if g_key:
                llm_result = await _call_gemini(prompt, g_key)
                if llm_result:
                    llm_used = "gemini-2.5-flash"
            if not llm_result and q_key:
                llm_result = await _call_groq(prompt, q_key)
                if llm_result:
                    llm_used = "groq (llama-3.3-70b)"
    except Exception:
        llm_result = None

    if not llm_result or not isinstance(llm_result, dict) or not llm_result.get("projects"):
        tailored = _deterministic_tailor(profile, jd_text, role, template_style, jd_keywords)
    else:
        cleaned_projects = []
        for p in llm_result.get("projects", []):
            raw_title = (p.get("name") or "").strip().lower()
            matched_key = None
            for k_str, canon in ALLOWED_TITLES_LOWER.items():
                if k_str in raw_title or raw_title in k_str:
                    matched_key = canon
                    break
            if not matched_key:
                continue
            links = PROJECT_LINKS.get(matched_key, {"github_url": "https://github.com/thenishantraj", "live_url": ""})
            clean_title = "Job Sniper Agent" if "Job_Portal_UI" in matched_key else format_project_title(matched_key)
            cleaned_projects.append(
                {
                    "name": clean_title,
                    "github_url": links["github_url"],
                    "live_url": links["live_url"],
                    "tech_stack": filter_project_tech_stack(p.get("tech_stack", []), template_style, allow_data_libs=_is_data_or_ai_role(template_style, role, jd_text))[:7],
                    "bullets": [sanitize_llm_brands(b) for b in p.get("bullets", [])[:3]],
                }
            )
            if len(cleaned_projects) >= 3:
                break

        if len(cleaned_projects) < 3:
            fallback = _deterministic_tailor(profile, jd_text, role, template_style, jd_keywords)
            existing_names = {cp["name"].lower() for cp in cleaned_projects}
            for fp in fallback["projects"]:
                if fp["name"].lower() not in existing_names:
                    cleaned_projects.append(fp)
                    existing_names.add(fp["name"].lower())
                if len(cleaned_projects) >= 3:
                    break

        injected_skills = _inject_jd_skills(
            llm_result.get("skills", {}),
            jd_keywords,
            allow_data_libs=_is_data_or_ai_role(template_style, role, jd_text),
        )
        tailored = {
            "summary": sanitize_fresher_summary(llm_result.get("summary", "")),
            "skills": _deduplicate_skills(injected_skills),
            "projects": cleaned_projects[:3],
            "certifications": [
                {"label": sanitize_llm_brands(c.get("label", "")), "detail": sanitize_llm_brands(c.get("detail", ""))}
                for c in llm_result.get("certifications", [])[:3]
            ],
            "llm_used": llm_used,
        }

    tailored["jd_keywords"] = jd_keywords
    tailored["before_score"] = before_score
    return tailored
