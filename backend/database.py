"""
Lightweight SQLite database manager for ATS Resume Forge history.
"""
import json
import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "history.db")


def get_conn() -> sqlite3.Connection:
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS resume_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                template_style TEXT NOT NULL,
                before_score INTEGER NOT NULL,
                after_score INTEGER NOT NULL,
                matched_keywords TEXT NOT NULL,
                missing_keywords TEXT NOT NULL,
                selected_projects TEXT NOT NULL,
                tex_content TEXT NOT NULL,
                pdf_filename TEXT,
                compile_status TEXT NOT NULL,
                llm_used TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_history(entry: Dict[str, Any]) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO resume_history (
                company, role, template_style, before_score, after_score,
                matched_keywords, missing_keywords, selected_projects,
                tex_content, pdf_filename, compile_status, llm_used, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry["company"],
                entry["role"],
                entry["template_style"],
                int(entry["before_score"]),
                int(entry["after_score"]),
                json.dumps(entry["matched_keywords"]),
                json.dumps(entry["missing_keywords"]),
                json.dumps(entry["selected_projects"]),
                entry["tex_content"],
                entry.get("pdf_filename"),
                entry.get("compile_status", "compiled"),
                entry.get("llm_used", "deterministic"),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_history(limit: int = 30) -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, company, role, template_style, before_score, after_score,
                   matched_keywords, missing_keywords, selected_projects,
                   pdf_filename, compile_status, llm_used, created_at
            FROM resume_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    result = []
    for r in rows:
        item = dict(r)
        item["matched_keywords"] = json.loads(item["matched_keywords"])
        item["missing_keywords"] = json.loads(item["missing_keywords"])
        item["selected_projects"] = json.loads(item["selected_projects"])
        result.append(item)
    return result


def get_history_item(item_id: int) -> Optional[Dict[str, Any]]:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM resume_history WHERE id = ?",
            (item_id,),
        ).fetchone()
    if not row:
        return None
    item = dict(row)
    item["matched_keywords"] = json.loads(item["matched_keywords"])
    item["missing_keywords"] = json.loads(item["missing_keywords"])
    item["selected_projects"] = json.loads(item["selected_projects"])
    return item


def delete_history_item(item_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM resume_history WHERE id = ?", (item_id,))
        conn.commit()
        return cur.rowcount > 0
