import hashlib
import chromadb
from pathlib import Path
import sqlite3
import json
from config import CHROMA_DB_DIR


class DBManager:
    def __init__(self):
        # Create directory if it does not exist
        if not CHROMA_DB_DIR.exists():
            CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
        self.collection = self.client.get_or_create_collection(name="downloads")

        # Initialize SQLite for state management
        self.sqlite_path = CHROMA_DB_DIR / "file_process_state.db"
        self.conn = sqlite3.connect(str(self.sqlite_path), check_same_thread=False)
        self._init_sqlite()

    def _init_sqlite(self):
        cursor = self.conn.cursor()
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS processed_files (
                            filepath TEXT PRIMARY KEY,
                            mtime REAL
                         )"""
        )
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS app_state (
                            key TEXT PRIMARY KEY,
                            value TEXT
                         )"""
        )
        self.conn.commit()

    def get_last_categories(self) -> list:
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM app_state WHERE key = 'categories'")
        row = cursor.fetchone()
        if row and row[0]:
            try:
                return json.loads(row[0])
            except json.JSONDecodeError:
                return []
        return []

    def set_last_categories(self, categories: list):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO app_state (key, value) VALUES (?, ?)",
            ("categories", json.dumps(categories)),
        )
        self.conn.commit()

    def is_file_processed(self, filepath: str, mtime: float) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT mtime FROM processed_files WHERE filepath = ?", (filepath,)
        )
        row = cursor.fetchone()
        if row:
            stored_mtime = row[0]
            if stored_mtime >= mtime:
                return True
        return False

    def mark_file_processed(self, filepath: str, mtime: float):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO processed_files (filepath, mtime) VALUES (?, ?)",
            (filepath, mtime),
        )
        self.conn.commit()

    def unmark_file_processed(self, filepath: str):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM processed_files WHERE filepath = ?", (filepath,))
        self.conn.commit()

    def remove_document(self, filepath: str):
        """Removes a document from ChromaDB and unmarks it as processed."""
        try:
            self.collection.delete(where={"filepath": filepath})
        except Exception as e:
            print(f"Error removing document from ChromaDB: {e}")
        self.unmark_file_processed(filepath)

    def hash_content(self, content: str) -> str:
        """Returns md5 hash of the given content string."""
        return hashlib.md5(content.encode("utf-8")).hexdigest()

    def add_document(self, content: str, filepath: str, category: str):
        """Adds or updates a document in ChromaDB with metadata-enriched text."""
        path_obj = Path(filepath)
        filename = path_obj.name
        ext = path_obj.suffix

        search_text = (
            f"File name: {filename}\nFile extension: {ext}\nFile category: {category}\n"
        )
        if content.strip():
            search_text += f"\nFile content:\n{content}"

        doc_id = self.hash_content(str(path_obj.resolve()) + search_text)
        metadata = {"filepath": filepath, "category": category}

        self.collection.upsert(
            ids=[doc_id], documents=[search_text], metadatas=[metadata]
        )

    def search(self, query: str, limit: int = 10) -> list[str]:
        """Searches for documents based on query text and returns matching file paths."""
        count = self.collection.count()
        if count == 0:
            return []

        actual_limit = min(limit, count)
        results = self.collection.query(query_texts=[query], n_results=actual_limit)

        filepaths = []
        if results["metadatas"] and len(results["metadatas"][0]) > 0:
            for meta in results["metadatas"][0]:
                filepaths.append(meta.get("filepath"))
        return filepaths
