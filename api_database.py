
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone



import os
from pathlib import Path

DEMO_MODE = os.getenv("OMNIVISION_DEMO", "0") == "1"

DB_PATH = (
    Path(__file__).resolve().parent
    / (
        "omnivision_demo.db"
        if DEMO_MODE
        else "omnivision.db"
    )
)



def get_connection():

    connection = sqlite3.connect(
        DB_PATH,
        timeout=15
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    with get_connection() as conn:

        conn.execute("PRAGMA journal_mode=WAL")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module TEXT NOT NULL,
                question TEXT,
                result TEXT NOT NULL,
                device TEXT,
                processing_time REAL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_module
            ON analysis_history(module)
        """)

        conn.commit()


def save_analysis(
    module,
    result,
    question="",
    device="CPU",
    processing_time=0
):
    if DEMO_MODE:
           return None
    timestamp = datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO analysis_history (
                module,
                question,
                result,
                device,
                processing_time,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            module,
            question,
            json.dumps(
                result,
                ensure_ascii=False,
                default=str
            ),
            device,
            float(processing_time),
            timestamp
        ))

        conn.commit()

        return cursor.lastrowid


def get_history(module=None, limit=200):
    if DEMO_MODE:
        return []

    limit = max(1, min(1000, int(limit)))

    with get_connection() as conn:

        if module:

            rows = conn.execute("""
                SELECT *
                FROM analysis_history
                WHERE module = ?
                ORDER BY id DESC
                LIMIT ?
            """, (module, limit)).fetchall()

        else:

            rows = conn.execute("""
                SELECT *
                FROM analysis_history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

    history = []

    for row in rows:

        record = dict(row)

        record["result"] = json.loads(
            record["result"]
        )

        history.append(record)

    return history


def delete_analysis(analysis_id):

    with get_connection() as conn:

        cursor = conn.execute("""
            DELETE FROM analysis_history
            WHERE id = ?
        """, (analysis_id,))

        conn.commit()

        return cursor.rowcount > 0


def clear_history():

    with get_connection() as conn:

        conn.execute(
            "DELETE FROM analysis_history"
        )

        conn.commit()


def get_analytics():

    if DEMO_MODE:
        return {
            "total": 0,
            "average_time": 0,
            "modules": [],
            "devices": [],
            "timeline": []
        }
    with get_connection() as conn:

        summary = conn.execute("""
            SELECT
                COUNT(*) AS total,
                COALESCE(
                    AVG(processing_time), 0
                ) AS average_time
            FROM analysis_history
        """).fetchone()

        modules = conn.execute("""
            SELECT
                module,
                COUNT(*) AS count
            FROM analysis_history
            GROUP BY module
        """).fetchall()

        devices = conn.execute("""
            SELECT
                device,
                COUNT(*) AS count
            FROM analysis_history
            GROUP BY device
        """).fetchall()

        timeline = conn.execute("""
            SELECT
                SUBSTR(created_at, 1, 10) AS date,
                COUNT(*) AS count
            FROM analysis_history
            GROUP BY date
            ORDER BY date
        """).fetchall()

    return {
        "total": summary["total"],
        "average_time": round(
            summary["average_time"], 2
        ),
        "modules": [
            dict(row) for row in modules
        ],
        "devices": [
            dict(row) for row in devices
        ],
        "timeline": [
            dict(row) for row in timeline
        ]
    }


if __name__ == "__main__":

    initialize_database()

    print("=" * 45)
    print("OmniVision AI Database")
    print("=" * 45)

    print("Database initialized successfully.")

    print("Database location:", DB_PATH)

    print("Analytics:", get_analytics())
