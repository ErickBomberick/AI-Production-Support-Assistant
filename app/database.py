import json
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path("data/tickets.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_db() -> None:
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            affected_module TEXT,
            error_log TEXT,
            category TEXT,
            priority TEXT,
            team TEXT,
            confidence REAL,
            customer_impact TEXT,
            likely_cause TEXT,
            missing_information TEXT,
            recommended_actions TEXT,
            internal_summary TEXT,
            customer_reply TEXT,
            status TEXT DEFAULT 'new',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cursor.execute("PRAGMA table_info(tickets)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "status" not in columns:
        cursor.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN status TEXT DEFAULT 'new'
            """
        )

    connection.commit()
    connection.close()


def save_ticket_analysis(
    title: str,
    description: str,
    affected_module: str | None,
    error_log: str | None,
    analysis: dict[str, Any],
) -> int:
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO tickets (
            title,
            description,
            affected_module,
            error_log,
            category,
            priority,
            team,
            confidence,
            customer_impact,
            likely_cause,
            missing_information,
            recommended_actions,
            internal_summary,
            customer_reply
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            description,
            affected_module,
            error_log,
            analysis.get("category"),
            analysis.get("priority"),
            analysis.get("team"),
            analysis.get("confidence"),
            analysis.get("customer_impact"),
            analysis.get("likely_cause"),
            json.dumps(analysis.get("missing_information", []), ensure_ascii=False),
            json.dumps(analysis.get("recommended_actions", []), ensure_ascii=False),
            analysis.get("internal_summary"),
            analysis.get("customer_reply"),
        ),
    )

    ticket_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return ticket_id


def get_tickets() -> list[dict[str, Any]]:
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            title,
            affected_module,
            category,
            priority,
            team,
            confidence,
            status,
            created_at
        FROM tickets
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()
    connection.close()

    return [dict(row) for row in rows]


def get_ticket_by_id(ticket_id: int) -> dict[str, Any] | None:
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM tickets
        WHERE id = ?
        """,
        (ticket_id,),
    )

    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None

    ticket = dict(row)

    ticket["missing_information"] = json.loads(ticket["missing_information"] or "[]")
    ticket["recommended_actions"] = json.loads(ticket["recommended_actions"] or "[]")

    return ticket

def update_ticket_status(ticket_id: int, status: str) -> dict[str, Any] | None:
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE tickets
        SET status = ?
        WHERE id = ?
        """,
        (status, ticket_id),
    )

    updated_rows = cursor.rowcount

    connection.commit()
    connection.close()

    if updated_rows == 0:
        return None

    return get_ticket_by_id(ticket_id)