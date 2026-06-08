import sqlite3
from config import DATABASE_PATH
import os

os.makedirs("./data", exist_ok=True)

def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS games (
            game_id TEXT PRIMARY KEY,
            crime_scene TEXT,
            killer_id TEXT,
            solved INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suspects (
            suspect_id TEXT,
            game_id TEXT,
            name TEXT,
            persona TEXT,
            alibi TEXT,
            what_they_know TEXT,
            is_killer INTEGER DEFAULT 0,
            PRIMARY KEY (suspect_id, game_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            suspect_id TEXT,
            game_id TEXT,
            role TEXT,
            content TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_game(game_id: str, crime_scene: str, killer_id: str):
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("""
        INSERT INTO games (game_id, crime_scene, killer_id)
        VALUES (?, ?, ?)
    """, (game_id, crime_scene, killer_id))
    conn.commit()
    conn.close()


def save_suspect(game_id: str, suspect: dict):
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("""
        INSERT INTO suspects (suspect_id, game_id, name, persona, alibi, what_they_know, is_killer)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        suspect["suspect_id"],
        game_id,
        suspect["name"],
        suspect["persona"],
        suspect["alibi"],
        suspect["what_they_know"],
        1 if suspect["is_killer"] else 0
    ))
    conn.commit()
    conn.close()


def get_game(game_id: str) -> dict:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM games WHERE game_id = ?", (game_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "game_id": row[0],
        "crime_scene": row[1],
        "killer_id": row[2],
        "solved": row[3]
    }


def get_suspects(game_id: str) -> list:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM suspects WHERE game_id = ?", (game_id,))
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "suspect_id": row[0],
            "game_id": row[1],
            "name": row[2],
            "persona": row[3],
            "alibi": row[4],
            "what_they_know": row[5],
            "is_killer": bool(row[6])
        }
        for row in rows
    ]


def get_suspect(game_id: str, suspect_id: str) -> dict:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM suspects WHERE game_id = ? AND suspect_id = ?",
        (game_id, suspect_id)
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "suspect_id": row[0],
        "game_id": row[1],
        "name": row[2],
        "persona": row[3],
        "alibi": row[4],
        "what_they_know": row[5],
        "is_killer": bool(row[6])
    }


def save_memory(game_id: str, suspect_id: str, role: str, content: str):
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("""
        INSERT INTO memory (suspect_id, game_id, role, content)
        VALUES (?, ?, ?, ?)
    """, (suspect_id, game_id, role, content))
    conn.commit()
    conn.close()


def get_memory(game_id: str, suspect_id: str) -> list:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, content FROM memory
        WHERE game_id = ? AND suspect_id = ?
        ORDER BY id ASC
    """, (game_id, suspect_id))
    rows = cursor.fetchall()
    conn.close()
    return [{"role": row[0], "content": row[1]} for row in rows]


def mark_solved(game_id: str):
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("UPDATE games SET solved = 1 WHERE game_id = ?", (game_id,))
    conn.commit()
    conn.close()