import hashlib
import chromadb
from pathlib import Path
from config import CHROMA_DB_DIR


class DBManager:
    def __init__(self):
        # Create directory if it does not exist
        if not CHROMA_DB_DIR.exists():
            CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
        self.collection = self.client.get_or_create_collection(name="downloads")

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

    def search(self, query: str, limit: int = 1) -> str:
        """Searches for a document based on query text and returns the file path of best match."""
        results = self.collection.query(query_texts=[query], n_results=limit)

        if results["metadatas"] and len(results["metadatas"][0]) > 0:
            return results["metadatas"][0][0].get("filepath")
        return None
