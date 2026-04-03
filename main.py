import os
import time
import sys
from config import CATEGORIES_DIR, CHROMA_DB_DIR, UNKNOWN_DIR, DOWNLOADS_DIR
from db import DBManager
from processor import Processor
from monitor import start_monitor
from pathlib import Path


def setup_directories():
    for d in [CATEGORIES_DIR, CHROMA_DB_DIR, UNKNOWN_DIR]:
        if not d.exists():
            d.mkdir(parents=True, exist_ok=True)
            print(f"Created directory: {d}")


def initial_scan(processor: Processor, db: DBManager):
    print("Performing initial scan of Downloads directory...")
    current_categories = processor.get_existing_categories()
    last_categories = db.get_last_categories()

    categories_changed = set(current_categories) != set(last_categories)

    if categories_changed:
        print("Categories have changed. Processing all files...")
        count = 0
        for entry in DOWNLOADS_DIR.iterdir():
            if entry.is_file():
                processor.process_file(str(entry))
                count += 1
        db.set_last_categories(current_categories)
        print(f"Initial scan completed. Processed {count} files.")
        return

    print("Checking for new or modified files...")
    count = 0
    for entry in DOWNLOADS_DIR.iterdir():
        if entry.is_file():
            filepath = str(entry)
            mtime = entry.stat().st_mtime
            if not db.is_file_processed(filepath, mtime):
                processor.process_file(filepath)
                count += 1
    print(f"Initial scan completed. Processed {count} new/modified files.")


def reprocess_all(processor: Processor, db: DBManager):
    print("Reprocessing all files due to new category detection...")
    count = 0
    for entry in DOWNLOADS_DIR.iterdir():
        if entry.is_file():
            processor.process_file(str(entry))
            count += 1

    db.set_last_categories(processor.get_existing_categories())
    print(f"Reprocessing completed. Processed {count} files.")


def main():
    print("Initializing AI Downloads Organizer...")
    setup_directories()

    db = DBManager()
    processor = Processor(db)

    initial_scan(processor, db)

    observer, handler = start_monitor(processor)
    print("Monitoring Downloads folder for changes...")

    print("Ready. Type search queries to find downloaded files. Type 'exit' to quit.")
    try:
        while True:
            if handler.should_reprocess:
                reprocess_all(processor, db)
                handler.should_reprocess = False

            sys.stdout.flush()
            query = input("> ")
            if query.strip().lower() in ["exit", "quit"]:
                break

            if not query.strip():
                continue

            filepaths = db.search(query)
            if filepaths:
                print(f"Matches found (most similar first):")
                for i, fp in enumerate(filepaths, 1):
                    print(f"  {i}. {fp}")
            else:
                print("No relevant files found.")

            time.sleep(0.1)

    except KeyboardInterrupt:
        pass
    finally:
        observer.stop()
        observer.join()
        print("Shutdown complete.")


if __name__ == "__main__":
    main()
