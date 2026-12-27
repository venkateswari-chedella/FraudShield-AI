import json
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "fraudshield.db"


def connect():
    return sqlite3.connect(DB)


def init_db():

    with connect() as con:

        con.execute("""
        CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_json TEXT NOT NULL,
            result_json TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)


def save_event(event, result):

    with connect() as con:

        cur = con.execute(
            """
            INSERT INTO events(event_json,result_json)
            VALUES(?,?)
            """,
            (json.dumps(event), json.dumps(result))
        )

        return cur.lastrowid


def list_events():

    with connect() as con:

        rows = con.execute(
            """
            SELECT id,result_json,created_at
            FROM events ORDER BY id DESC LIMIT 100
            """
        ).fetchall()

    output = []

    for row in rows:

        result = json.loads(row[1])

        output.append({
            "event_id": row[0],
            "risk_level": result["risk_level"],
            "prediction": result["prediction"],
            "created_at": row[2]
        })

    return output


def get_event(event_id):

    with connect() as con:

        row = con.execute(
            """
            SELECT event_json,result_json,created_at
            FROM events WHERE id=?
            """,
            (event_id,)
        ).fetchone()

    if not row:
        return None

    return {
        "event_id": event_id,
        "event": json.loads(row[0]),
        "assessment": json.loads(row[1]),
        "created_at": row[2]
    }
