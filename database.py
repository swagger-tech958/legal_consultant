import sqlite3
from datetime import datetime

DB_PATH = "legal_history.db"


class ChatDatabase:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS chats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    is_user INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
                )
            """)

    def create_chat(self, title: str = "Новая консультация") -> int:
        now = datetime.now().strftime("%d.%m %H:%M")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO chats (title, created_at) VALUES (?, ?)",
                (title, now),
            )
            return cursor.lastrowid

    def update_chat_title(self, chat_id: int, new_title: str):
        short_title = new_title[:32] + ("..." if len(new_title) > 32 else "")
        with self._connect() as conn:
            conn.execute("UPDATE chats SET title = ? WHERE id = ?", (short_title, chat_id))

    def get_all_chats(self):
        with self._connect() as conn:
            cursor = conn.execute("SELECT id, title, created_at FROM chats ORDER BY id DESC")
            return cursor.fetchall()

    def add_message(self, chat_id: int, is_user: bool, content: str):
        now = datetime.now().strftime("%H:%M")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO messages (chat_id, is_user, content, created_at) VALUES (?, ?, ?, ?)",
                (chat_id, 1 if is_user else 0, content, now),
            )

    def get_messages(self, chat_id: int):
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT is_user, content FROM messages WHERE chat_id = ? ORDER BY id ASC",
                (chat_id,),
            )
            return [(bool(row[0]), row[1]) for row in cursor.fetchall()]

    def delete_chat(self, chat_id: int):
        with self._connect() as conn:
            conn.execute("DELETE FROM chats WHERE id = ?", (chat_id,))