"""
data/database.py

SQLite connection and query helpers.
All DB interaction flows through this module — agents never touch SQLite directly.
"""

from __future__ import annotations
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

from data.models import (
    Attempt,
    DomainPerformance,
    Question,
    Session,
)

# Default DB path — overridden by DB_PATH env var
DEFAULT_DB_PATH = Path(__file__).parent.parent / "data" / "simulator.db"


def get_db_path() -> Path:
    return Path(os.getenv("DB_PATH", str(DEFAULT_DB_PATH)))


@contextmanager
def get_connection():
    """Context manager for SQLite connections with WAL mode enabled."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ─────────────────────────────────────────
# SESSION OPERATIONS
# ─────────────────────────────────────────

def create_session(mode: str, target_domain: Optional[int] = None) -> Session:
    session = Session(
        id=str(uuid.uuid4()),
        mode=mode,
        target_domain=target_domain,
    )
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO sessions (id, mode, target_domain, started_at, status)
            VALUES (?, ?, ?, ?, 'active')
            """,
            (session.id, session.mode, session.target_domain, session.started_at),
        )
    return session


def end_session(session_id: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE sessions
            SET ended_at = ?, status = 'completed'
            WHERE id = ?
            """,
            (datetime.utcnow(), session_id),
        )


def get_session(session_id: str) -> Optional[Session]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ).fetchone()
    if not row:
        return None
    return Session(
        id=row["id"],
        mode=row["mode"],
        target_domain=row["target_domain"],
        started_at=datetime.fromisoformat(row["started_at"]),
        ended_at=datetime.fromisoformat(row["ended_at"]) if row["ended_at"] else None,
        total_questions=row["total_questions"],
        correct_count=row["correct_count"],
        status=row["status"],
    )


# ─────────────────────────────────────────
# QUESTION OPERATIONS
# ─────────────────────────────────────────

def save_question(q: Question) -> None:
    """
    Insert a new question. Ignores if the question ID already exists.
    Use update_question_distractors() to populate distractor explanations separately —
    never call save_question() again on an existing record, as it will no-op and
    leave distractor fields untouched rather than overwriting them.
    """
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO questions (
                id, domain, topic, difficulty, scenario_text,
                choice_a, choice_b, choice_c, choice_d,
                correct_choice, explanation,
                distractor_a, distractor_b, distractor_c, distractor_d,
                source, quality_flagged, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                q.id, q.domain, q.topic, q.difficulty, q.scenario_text,
                q.choice_a, q.choice_b, q.choice_c, q.choice_d,
                q.correct_choice, q.explanation,
                q.distractor_a, q.distractor_b, q.distractor_c, q.distractor_d,
                q.source, int(q.quality_flagged), q.created_at,
            ),
        )


def update_question_distractors(
    question_id: str,
    distractor_a: Optional[str],
    distractor_b: Optional[str],
    distractor_c: Optional[str],
    distractor_d: Optional[str],
) -> None:
    """
    Populate distractor explanations on an existing question record.
    Called by the DistractorAnalyzer after it runs — separate from save_question()
    so the two writes never interfere with each other.
    """
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE questions
            SET distractor_a = ?,
                distractor_b = ?,
                distractor_c = ?,
                distractor_d = ?
            WHERE id = ?
            """,
            (distractor_a, distractor_b, distractor_c, distractor_d, question_id),
        )


def get_question(question_id: str) -> Optional[Question]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM questions WHERE id = ?", (question_id,)
        ).fetchone()
    if not row:
        return None
    return _row_to_question(row)


def flag_question(question_id: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE questions SET quality_flagged = 1 WHERE id = ?",
            (question_id,),
        )


def _row_to_question(row: sqlite3.Row) -> Question:
    return Question(
        id=row["id"],
        domain=row["domain"],
        topic=row["topic"],
        difficulty=row["difficulty"],
        scenario_text=row["scenario_text"],
        choice_a=row["choice_a"],
        choice_b=row["choice_b"],
        choice_c=row["choice_c"],
        choice_d=row["choice_d"],
        correct_choice=row["correct_choice"],
        explanation=row["explanation"],
        distractor_a=row["distractor_a"],
        distractor_b=row["distractor_b"],
        distractor_c=row["distractor_c"],
        distractor_d=row["distractor_d"],
        source=row["source"],
        quality_flagged=bool(row["quality_flagged"]),
        created_at=datetime.fromisoformat(row["created_at"]),
    )


# ─────────────────────────────────────────
# ATTEMPT OPERATIONS
# ─────────────────────────────────────────

def save_attempt(attempt: Attempt) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO attempts (
                id, session_id, question_id, domain, topic,
                user_choice, correct_choice, is_correct,
                time_taken_sec, attempted_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                attempt.id, attempt.session_id, attempt.question_id,
                attempt.domain, attempt.topic,
                attempt.user_choice, attempt.correct_choice,
                int(attempt.is_correct), attempt.time_taken_sec,
                attempt.attempted_at,
            ),
        )
        # Update session counters
        conn.execute(
            """
            UPDATE sessions
            SET total_questions = total_questions + 1,
                correct_count = correct_count + ?
            WHERE id = ?
            """,
            (int(attempt.is_correct), attempt.session_id),
        )
        # Update domain performance
        conn.execute(
            """
            UPDATE domain_performance
            SET total_attempts = total_attempts + 1,
                correct_count = correct_count + ?,
                accuracy = CAST(correct_count + ? AS REAL) / (total_attempts + 1),
                last_attempted = ?
            WHERE domain = ?
            """,
            (
                int(attempt.is_correct), int(attempt.is_correct),
                datetime.utcnow(), attempt.domain,
            ),
        )
        # Track distractor pattern if wrong
        if not attempt.is_correct and attempt.user_choice != "SKIP":
            conn.execute(
                """
                INSERT INTO distractor_patterns (domain, topic, wrong_choice, chosen_count, last_chosen)
                VALUES (?, ?, ?, 1, ?)
                ON CONFLICT(domain, topic, wrong_choice)
                DO UPDATE SET
                    chosen_count = chosen_count + 1,
                    last_chosen  = excluded.last_chosen
                """,
                (attempt.domain, attempt.topic, attempt.user_choice, datetime.utcnow()),
            )


# ─────────────────────────────────────────
# PERFORMANCE QUERIES
# ─────────────────────────────────────────

def get_all_domain_performance() -> list[DomainPerformance]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM domain_performance ORDER BY domain"
        ).fetchall()
    return [
        DomainPerformance(
            domain=row["domain"],
            domain_name=row["domain_name"],
            total_attempts=row["total_attempts"],
            correct_count=row["correct_count"],
            accuracy=row["accuracy"],
            last_attempted=datetime.fromisoformat(row["last_attempted"]) if row["last_attempted"] else None,
        )
        for row in rows
    ]


def get_weak_topics(domain: int, limit: int = 3) -> list[dict]:
    """Return topics in a domain with the lowest accuracy."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT topic,
                   COUNT(*) as attempts,
                   SUM(is_correct) as correct,
                   CAST(SUM(is_correct) AS REAL) / COUNT(*) as accuracy
            FROM attempts
            WHERE domain = ?
            GROUP BY topic
            HAVING attempts >= 2
            ORDER BY accuracy ASC
            LIMIT ?
            """,
            (domain, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def get_recent_attempts(limit: int = 20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT a.*, q.scenario_text
            FROM attempts a
            JOIN questions q ON a.question_id = q.id
            ORDER BY a.attempted_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_missed_questions(limit: int = 50) -> list[dict]:
    """Return recently missed questions for the weak question log."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT q.*, a.user_choice, a.attempted_at
            FROM attempts a
            JOIN questions q ON a.question_id = q.id
            WHERE a.is_correct = 0 AND a.user_choice != 'SKIP'
            ORDER BY a.attempted_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
