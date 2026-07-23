"""
database.py
------------
SQLite-Datenbank für Konversationen, Feedback und Optimierungsvorschläge.
Bewusst einfach gehalten (keine ORM) - für diesen Anwendungsfall völlig ausreichend.
"""

import sqlite3
import uuid
import json
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).parent.parent / "data" / "feedback.db"


@contextmanager
def get_db():
    """Context Manager für DB-Verbindungen - schließt immer sauber."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Erstellt alle benötigten Tabellen, falls sie noch nicht existieren."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS conversations (
                id          TEXT PRIMARY KEY,
                session_id  TEXT,
                question    TEXT NOT NULL,
                answer      TEXT NOT NULL,
                sources     TEXT,
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS feedback (
                id              TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                rating          INTEGER NOT NULL,
                comment         TEXT,
                created_at      TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id)
            );

            CREATE TABLE IF NOT EXISTS optimizations (
                id          TEXT PRIMARY KEY,
                type        TEXT NOT NULL,
                topic       TEXT,
                description TEXT,
                suggestion  TEXT,
                status      TEXT NOT NULL DEFAULT 'pending',
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sync_log (
                id          TEXT PRIMARY KEY,
                filename    TEXT NOT NULL,
                action      TEXT NOT NULL,
                status      TEXT NOT NULL,
                detail      TEXT,
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS schedule_times (
                id          TEXT PRIMARY KEY,
                time_hhmm   TEXT NOT NULL,
                enabled     INTEGER NOT NULL DEFAULT 1,
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS agent_run_log (
                id          TEXT PRIMARY KEY,
                trigger     TEXT NOT NULL,
                status      TEXT NOT NULL,
                summary     TEXT,
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS duplicate_candidates (
                id              TEXT PRIMARY KEY,
                slug_a          TEXT NOT NULL,
                slug_b          TEXT NOT NULL,
                similarity_text REAL NOT NULL,
                similarity_llm  REAL,
                confirmed       INTEGER NOT NULL DEFAULT 0,
                status          TEXT NOT NULL DEFAULT 'pending',
                created_at      TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS scan_log (
                id              TEXT PRIMARY KEY,
                pages_scanned   INTEGER NOT NULL,
                candidates_found INTEGER NOT NULL,
                created_at      TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS imported_pairs (
                content_hash TEXT PRIMARY KEY,
                conv_id      TEXT,
                created_at   TEXT NOT NULL
            );
        """)

        # Migration fuer bereits bestehende Datenbanken: 'optimizations' wurde
        # urspruenglich ohne answer_source angelegt (CREATE TABLE IF NOT EXISTS
        # legt die Spalte bei einer schon existierenden Tabelle nicht nachtraeglich an).
        _ensure_column(conn, "optimizations", "answer_source", "TEXT")

        # Sinnvolle Default-Werte beim allerersten Start setzen,
        # ohne bestehende Einstellungen zu ueberschreiben.
        _set_default_setting(conn, "llm_provider", "openrouter")
        _set_default_setting(conn, "llm_model", "openrouter/free")


def _ensure_column(conn, table: str, column: str, col_type: str):
    """Fuegt einer bestehenden Tabelle eine Spalte hinzu, falls sie fehlt.
    SQLite kennt kein 'ADD COLUMN IF NOT EXISTS', daher erst per PRAGMA pruefen."""
    existing = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in existing:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")


def _set_default_setting(conn, key: str, value: str):
    conn.execute(
        "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
        (key, value)
    )


def save_conversation(conv_id: str, session_id: str, question: str, answer: str, sources: list):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO conversations (id, session_id, question, answer, sources, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (conv_id, session_id, question, answer, json.dumps(sources, ensure_ascii=False),
             datetime.utcnow().isoformat())
        )


def save_feedback(conversation_id: str, rating: int, comment: str | None = None):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO feedback (id, conversation_id, rating, comment, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (str(uuid.uuid4()), conversation_id, rating, comment, datetime.utcnow().isoformat())
        )


def get_negative_feedback(days: int = 7) -> list[dict]:
    """Liefert alle negativ bewerteten Konversationen der letzten N Tage."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT c.id, c.question, c.answer, f.comment, c.created_at
               FROM conversations c
               JOIN feedback f ON f.conversation_id = c.id
               WHERE f.rating = -1
               AND c.created_at > datetime('now', ?)
               ORDER BY c.created_at DESC""",
            (f'-{days} days',)
        ).fetchall()
        return [dict(row) for row in rows]


def get_positive_feedback(days: int = 7) -> list[dict]:
    """Liefert alle positiv bewerteten Konversationen der letzten N Tage."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT c.id, c.question, c.answer, c.created_at
               FROM conversations c
               JOIN feedback f ON f.conversation_id = c.id
               WHERE f.rating = 1
               AND c.created_at > datetime('now', ?)
               ORDER BY c.created_at DESC""",
            (f'-{days} days',)
        ).fetchall()
        return [dict(row) for row in rows]


def create_optimization(opt_type: str, topic: str = None, description: str = None,
                         suggestion: str = None) -> str:
    opt_id = str(uuid.uuid4())
    with get_db() as conn:
        conn.execute(
            """INSERT INTO optimizations (id, type, topic, description, suggestion, status, created_at)
               VALUES (?, ?, ?, ?, ?, 'pending', ?)""",
            (opt_id, opt_type, topic, description, suggestion, datetime.utcnow().isoformat())
        )
    return opt_id


def get_pending_optimizations() -> list[dict]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM optimizations WHERE status = 'pending' ORDER BY created_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def update_optimization_status(opt_id: str, status: str):
    with get_db() as conn:
        conn.execute("UPDATE optimizations SET status = ? WHERE id = ?", (status, opt_id))


def resolve_optimization(opt_id: str, answer_source: str):
    """
    Markiert eine offene Frage als beantwortet und speichert den Slug der
    Wiki-Seite, die sie beantwortet. Wird vom question_agent.py aufgerufen
    (Tool 'resolve_question') und speist die BEANTWORTET_IN-Kante im
    Wissensgraphen (siehe graph_builder.build_graph()).
    """
    with get_db() as conn:
        conn.execute(
            "UPDATE optimizations SET status = 'resolved', answer_source = ? WHERE id = ?",
            (answer_source, opt_id)
        )


def log_sync(filename: str, action: str, status: str, detail: str = ""):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO sync_log (id, filename, action, status, detail, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (str(uuid.uuid4()), filename, action, status, detail, datetime.utcnow().isoformat())
        )


def get_sync_log(action: str | None = None, limit: int = 10) -> list[dict]:
    """Verlauf von log_sync()-Eintraegen, z.B. fuer die Chat-Import-Historie."""
    with get_db() as conn:
        query = "SELECT * FROM sync_log"
        params: tuple = ()
        if action:
            query += " WHERE action = ?"
            params = (action,)
        query += " ORDER BY created_at DESC LIMIT ?"
        rows = conn.execute(query, params + (limit,)).fetchall()
        return [dict(row) for row in rows]


# ---------- Chat-Import Dedup (imported_pairs) --------------------------------

def is_pair_imported(content_hash: str) -> bool:
    """
    Prueft ob ein Frage/Antwort-Paar (per Hash ueber Frage+Antwort-Text)
    bereits importiert wurde - unabhaengig von Dateiname, Chunk-Aufteilung
    oder einer spaeteren Umbenennung der Ursprungskonversation.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT 1 FROM imported_pairs WHERE content_hash = ?", (content_hash,)
        ).fetchone()
        return row is not None


def mark_pair_imported(content_hash: str, conv_id: str):
    with get_db() as conn:
        conn.execute(
            """INSERT OR IGNORE INTO imported_pairs (content_hash, conv_id, created_at)
               VALUES (?, ?, ?)""",
            (content_hash, conv_id, datetime.utcnow().isoformat())
        )


def get_dashboard_stats() -> dict:
    """Aggregierte Statistiken für das Dashboard."""
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) AS c FROM conversations").fetchone()["c"]
        positive = conn.execute("SELECT COUNT(*) AS c FROM feedback WHERE rating = 1").fetchone()["c"]
        negative = conn.execute("SELECT COUNT(*) AS c FROM feedback WHERE rating = -1").fetchone()["c"]

        worst_topics = conn.execute("""
            SELECT c.question, COUNT(*) AS negative_count
            FROM conversations c
            JOIN feedback f ON f.conversation_id = c.id
            WHERE f.rating = -1
            GROUP BY c.question
            ORDER BY negative_count DESC
            LIMIT 10
        """).fetchall()

        recent_negative = conn.execute("""
            SELECT c.question, c.answer, f.comment, c.created_at
            FROM conversations c
            JOIN feedback f ON f.conversation_id = c.id
            WHERE f.rating = -1
            ORDER BY c.created_at DESC
            LIMIT 10
        """).fetchall()

        pending_opts = conn.execute(
            "SELECT COUNT(*) AS c FROM optimizations WHERE status = 'pending'"
        ).fetchone()["c"]

        last_syncs = conn.execute(
            "SELECT * FROM sync_log ORDER BY created_at DESC LIMIT 10"
        ).fetchall()

        return {
            "total_conversations": total,
            "positive": positive,
            "negative": negative,
            "worst_topics": [dict(r) for r in worst_topics],
            "recent_negative": [dict(r) for r in recent_negative],
            "pending_optimizations": pending_opts,
            "last_syncs": [dict(r) for r in last_syncs],
        }


# ---------- Settings (LLM-Provider/Modell, persistente Konfiguration) ----------

def get_setting(key: str, default: str | None = None) -> str | None:
    with get_db() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO settings (key, value) VALUES (?, ?)
               ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
            (key, value)
        )


def get_all_settings() -> dict:
    with get_db() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
        return {row["key"]: row["value"] for row in rows}


# ---------- Zeitplan (feste Uhrzeiten für den automatischen Agent-Lauf) ----------

def add_schedule_time(time_hhmm: str) -> str:
    """time_hhmm im Format 'HH:MM', z.B. '08:00'."""
    entry_id = str(uuid.uuid4())
    with get_db() as conn:
        conn.execute(
            """INSERT INTO schedule_times (id, time_hhmm, enabled, created_at)
               VALUES (?, ?, 1, ?)""",
            (entry_id, time_hhmm, datetime.utcnow().isoformat())
        )
    return entry_id


def remove_schedule_time(entry_id: str):
    with get_db() as conn:
        conn.execute("DELETE FROM schedule_times WHERE id = ?", (entry_id,))


def set_schedule_time_enabled(entry_id: str, enabled: bool):
    with get_db() as conn:
        conn.execute(
            "UPDATE schedule_times SET enabled = ? WHERE id = ?",
            (1 if enabled else 0, entry_id)
        )


def get_schedule_times(only_enabled: bool = False) -> list[dict]:
    with get_db() as conn:
        query = "SELECT * FROM schedule_times"
        if only_enabled:
            query += " WHERE enabled = 1"
        query += " ORDER BY time_hhmm ASC"
        rows = conn.execute(query).fetchall()
        return [dict(row) for row in rows]


# ---------- Agent-Run-Log (Verlauf automatischer + manueller Läufe) ----------

def log_agent_run(trigger: str, status: str, summary: str | None = None):
    """trigger: 'manual' | 'scheduled'."""
    with get_db() as conn:
        conn.execute(
            """INSERT INTO agent_run_log (id, trigger, status, summary, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (str(uuid.uuid4()), trigger, status, summary, datetime.utcnow().isoformat())
        )


def get_last_agent_run() -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM agent_run_log ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
        return dict(row) if row else None


def get_agent_run_log(limit: int = 20) -> list[dict]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM agent_run_log ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]


def was_already_triggered_today(time_hhmm: str) -> bool:
    """
    Prueft ob fuer eine bestimmte geplante Uhrzeit heute bereits ein
    'scheduled'-Lauf protokolliert wurde - verhindert Mehrfachausloesung
    innerhalb derselben Minute/desselben Scheduler-Intervalls.
    """
    today = datetime.utcnow().date().isoformat()
    with get_db() as conn:
        row = conn.execute(
            """SELECT COUNT(*) AS c FROM agent_run_log
               WHERE trigger = 'scheduled'
               AND summary LIKE ?
               AND created_at LIKE ?""",
            (f"%[{time_hhmm}]%", f"{today}%")
        ).fetchone()
        return row["c"] > 0


# ---------- Duplikat-Kandidaten -----------------------------------------------

def upsert_duplicate_candidate(slug_a: str, slug_b: str,
                                similarity_text: float,
                                similarity_llm: float | None = None) -> str:
    """
    Legt einen Duplikat-Kandidaten an oder aktualisiert ihn.
    Stellt sicher dass (slug_a, slug_b) immer in sortierter Reihenfolge
    gespeichert wird, um doppelte Einträge zu vermeiden.
    """
    a, b = sorted([slug_a, slug_b])
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM duplicate_candidates WHERE slug_a = ? AND slug_b = ?",
            (a, b)
        ).fetchone()
        if existing:
            conn.execute(
                """UPDATE duplicate_candidates
                   SET similarity_text = ?, similarity_llm = ?, status = 'pending', created_at = ?
                   WHERE id = ?""",
                (similarity_text, similarity_llm, datetime.utcnow().isoformat(), existing["id"])
            )
            return existing["id"]
        entry_id = str(uuid.uuid4())
        conn.execute(
            """INSERT INTO duplicate_candidates
               (id, slug_a, slug_b, similarity_text, similarity_llm, status, created_at)
               VALUES (?, ?, ?, ?, ?, 'pending', ?)""",
            (entry_id, a, b, similarity_text, similarity_llm, datetime.utcnow().isoformat())
        )
        return entry_id


def get_duplicate_candidates(status: str | None = None) -> list[dict]:
    with get_db() as conn:
        query = "SELECT * FROM duplicate_candidates"
        params: tuple = ()
        if status:
            query += " WHERE status = ?"
            params = (status,)
        query += " ORDER BY COALESCE(similarity_llm, similarity_text) DESC"
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def update_duplicate_status(entry_id: str, status: str):
    """status: 'pending' | 'merged' | 'rejected' | 'ignored'"""
    with get_db() as conn:
        conn.execute(
            "UPDATE duplicate_candidates SET status = ? WHERE id = ?",
            (status, entry_id)
        )


def log_scan(pages_scanned: int, candidates_found: int):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO scan_log (id, pages_scanned, candidates_found, created_at)
               VALUES (?, ?, ?, ?)""",
            (str(uuid.uuid4()), pages_scanned, candidates_found, datetime.utcnow().isoformat())
        )


def get_last_scan() -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM scan_log ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
        return dict(row) if row else None


# ---------- Offene Fragen nach Status (fuer den Wissensgraph) -----------------

def get_all_questions_by_status() -> dict[str, list[dict]]:
    """
    Liefert alle offenen Fragen (Typ 'knowledge_gap' aus der optimizations-Tabelle,
    siehe tools.flag_open_question), gruppiert nach Status.
    Wird von graph_builder.build_graph() genutzt, um Fragen als eigene Knoten
    im Wissensgraphen darzustellen.
    """
    grouped: dict[str, list[dict]] = {"pending": [], "checked": [], "resolved": []}
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM optimizations WHERE type = 'knowledge_gap' ORDER BY created_at DESC"
        ).fetchall()
    for row in rows:
        item = dict(row)
        grouped.setdefault(item["status"], []).append(item)
    return grouped


def days_since_last_scan() -> int | None:
    """Gibt die Anzahl Tage seit dem letzten Scan zurück, oder None wenn nie gescannt."""
    last = get_last_scan()
    if not last:
        return None
    last_dt = datetime.fromisoformat(last["created_at"])
    delta = datetime.utcnow() - last_dt
    return delta.days
