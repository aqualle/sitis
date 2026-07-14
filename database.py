import sqlite3
import pickle
from typing import Optional, Dict, Any, Tuple
from models import Game

DB_NAME = "game_state.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    # Таблица для игр (BLOB для объекта Game)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS games (
            user_id INTEGER PRIMARY KEY,
            game_blob BLOB NOT NULL
        )
    """)
    # Таблица для ID сообщений
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            user_id INTEGER PRIMARY KEY,
            status_id INTEGER,
            carousel_id INTEGER
        )
    """)
    # Таблица для кэша (статус и карусель)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cache (
            key TEXT PRIMARY KEY,
            value_blob BLOB NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------- Работа с играми ----------
def save_game(user_id: int, game: Game):
    conn = get_connection()
    cursor = conn.cursor()
    blob = pickle.dumps(game)
    cursor.execute(
        "REPLACE INTO games (user_id, game_blob) VALUES (?, ?)", (user_id, blob))
    conn.commit()
    conn.close()


def load_game(user_id: int) -> Optional[Game]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT game_blob FROM games WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return pickle.loads(row["game_blob"])
    return None


def load_all_games() -> Dict[int, Game]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, game_blob FROM games")
    rows = cursor.fetchall()
    conn.close()
    result = {}
    for row in rows:
        try:
            game = pickle.loads(row["game_blob"])
            result[row["user_id"]] = game
        except Exception as e:
            print(f"Error loading game for user {row['user_id']}: {e}")
    return result


def delete_game(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM games WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


# ---------- Работа с сообщениями ----------
def save_messages(user_id: int, status_id: int, carousel_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("REPLACE INTO messages (user_id, status_id, carousel_id) VALUES (?, ?, ?)",
                   (user_id, status_id, carousel_id))
    conn.commit()
    conn.close()


def load_messages(user_id: int) -> Optional[Dict[str, int]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT status_id, carousel_id FROM messages WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"status": row["status_id"], "carousel": row["carousel_id"]}
    return None


def load_all_messages() -> Dict[int, Dict[str, int]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, status_id, carousel_id FROM messages")
    rows = cursor.fetchall()
    conn.close()
    result = {}
    for row in rows:
        result[row["user_id"]] = {
            "status": row["status_id"],
            "carousel": row["carousel_id"],
        }
    return result


def delete_messages(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


# ---------- Работа с кэшем ----------
def save_cache(key: str, value: Any):
    conn = get_connection()
    cursor = conn.cursor()
    blob = pickle.dumps(value)
    cursor.execute(
        "REPLACE INTO cache (key, value_blob) VALUES (?, ?)", (key, blob))
    conn.commit()
    conn.close()


def load_cache(key: str) -> Optional[Any]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT value_blob FROM cache WHERE key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return pickle.loads(row["value_blob"])
    return None


def load_all_cache() -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT key, value_blob FROM cache")
    rows = cursor.fetchall()
    conn.close()
    result = {}
    for row in rows:
        try:
            result[row["key"]] = pickle.loads(row["value_blob"])
        except:
            pass
    return result


def delete_cache(key: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cache WHERE key = ?", (key,))
    conn.commit()
    conn.close()
