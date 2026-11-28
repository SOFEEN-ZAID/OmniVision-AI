
import json
import sqlite3

from pathlib import Path
from collections import Counter
from datetime import datetime

DB_PATH = Path(__file__).parent / "omnivision.db"


def get_advanced_analytics():

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        summary = dict(conn.execute("""
            SELECT
                COUNT(*) AS total,
                COALESCE(AVG(processing_time), 0)
                    AS average_time,
                COALESCE(MIN(processing_time), 0)
                    AS fastest_time,
                COALESCE(MAX(processing_time), 0)
                    AS slowest_time,
                COALESCE(SUM(processing_time), 0)
                    AS total_processing_time
            FROM analysis_history
        """).fetchone())

        modules = [
            dict(row)
            for row in conn.execute("""
                SELECT
                    module,
                    COUNT(*) AS count,
                    ROUND(AVG(processing_time), 3)
                        AS average_time,
                    ROUND(MIN(processing_time), 3)
                        AS fastest_time,
                    ROUND(MAX(processing_time), 3)
                        AS slowest_time
                FROM analysis_history
                GROUP BY module
                ORDER BY count DESC
            """)
        ]

        devices = [
            dict(row)
            for row in conn.execute("""
                SELECT
                    COALESCE(device, 'Unknown') AS device,
                    COUNT(*) AS count
                FROM analysis_history
                GROUP BY device
            """)
        ]

        timeline = [
            dict(row)
            for row in conn.execute("""
                SELECT
                    SUBSTR(created_at, 1, 10) AS date,
                    COUNT(*) AS count,
                    ROUND(AVG(processing_time), 3)
                        AS average_time
                FROM analysis_history
                GROUP BY date
                ORDER BY date
            """)
        ]

        records = conn.execute("""
            SELECT module, result
            FROM analysis_history
        """).fetchall()

    objects = Counter()
    gestures = Counter()

    for row in records:

        try:

            result = json.loads(row["result"])

        except (TypeError, ValueError):

            continue

        if not isinstance(result, dict):

            continue

        for detection in result.get("detections", []):

            name = detection.get("object")

            if name:

                objects[name] += 1

        if row["module"] == "Gesture Recognition":

            for event in result.get("history", []):

                gesture = event.get("gesture")

                if gesture:

                    gestures[gesture] += 1

    for key in summary:

        if isinstance(summary[key], float):

            summary[key] = round(summary[key], 3)

    return {
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "summary": summary,
        "modules": modules,
        "devices": devices,
        "timeline": timeline,
        "objects": [
            {"name": name, "count": count}
            for name, count in objects.most_common()
        ],
        "gestures": [
            {"name": name, "count": count}
            for name, count in gestures.most_common()
        ]
    }


if __name__ == "__main__":

    print(
        json.dumps(
            get_advanced_analytics(),
            indent=4,
            ensure_ascii=False
        )
    )
