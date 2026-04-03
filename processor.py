import os
from pydantic import BaseModel, Field
import ollama
from pathlib import Path
from db import DBManager
from document_reader import get_content
from config import CATEGORIES_DIR, UNKNOWN_DIR


class CategoryResponse(BaseModel):
    category: str = Field(description="The determined category for the document.")


class Processor:
    def __init__(self, db: DBManager):
        self.db = db

    def get_existing_categories(self) -> list:
        categories = []
        if CATEGORIES_DIR.exists():
            for entry in CATEGORIES_DIR.iterdir():
                if entry.is_dir() and entry.name not in ["_chroma_db_data", "unknown"]:
                    categories.append(entry.name)
        return categories

    def determine_category(self, text_content: str, available_categories: list) -> str:
        if not text_content:
            return "unknown"
        if not available_categories:
            return "unknown"

        prompt = (
            f"Given the following list of permissible categories: {', '.join(available_categories)}\n\n"
            f"Analyze the content below and determine which category it belongs to.\n"
            f"If none of the categories are a good fit, return 'unknown'.\n\n"
            f"Content:\n{text_content[:2000]}"
        )
        try:
            response = ollama.chat(
                model="llama3.2",
                messages=[{"role": "user", "content": prompt}],
                format=CategoryResponse.model_json_schema(),
            )
            parsed = CategoryResponse.model_validate_json(
                response["message"]["content"]
            )
            category = parsed.category.strip()

            if category in available_categories:
                return category
            return "unknown"
        except Exception as e:
            print(f"Error classifying content: {e}")
            return "unknown"

    def create_link(self, source_path: Path, category_name: str) -> None:
        if category_name == "unknown":
            target_dir = UNKNOWN_DIR
        else:
            target_dir = CATEGORIES_DIR / category_name

        if not target_dir.exists():
            target_dir.mkdir(parents=True, exist_ok=True)

        target_path = target_dir / source_path.name

        if not target_path.exists():
            try:
                os.symlink(str(source_path.resolve()), str(target_path))
            except FileExistsError:
                pass
            except Exception as e:
                print(f"Error creating link for {source_path}: {e}")

    def process_file(self, file_path: str):
        print(f"Processing file: {file_path}")
        path = Path(file_path)
        if not path.is_file():
            return

        content = get_content(file_path)
        categories = self.get_existing_categories()

        category = "unknown"
        if content:
            category = self.determine_category(content, categories)

        self.create_link(path, category)
        self.db.add_document(content, file_path, category)
        self.db.mark_file_processed(file_path, path.stat().st_mtime)

        print(f"Processed: {path.name} -> {category}/")

    def handle_deleted_file(self, file_path: str):
        print(f"Handling deleted file: {file_path}")
        path = Path(file_path)

        search_dirs = [UNKNOWN_DIR]
        if CATEGORIES_DIR.exists():
            for entry in CATEGORIES_DIR.iterdir():
                if entry.is_dir() and entry.name not in ["_chroma_db_data", "unknown"]:
                    search_dirs.append(entry)

        for search_dir in search_dirs:
            if search_dir.exists():
                target_path = search_dir / path.name
                if target_path.is_symlink():
                    try:
                        target_path.unlink()
                        print(f"Removed broken link: {target_path}")
                    except Exception as e:
                        print(f"Error removing link {target_path}: {e}")

        self.db.remove_document(file_path)
        print(f"Cleaned up records for: {path.name}")
