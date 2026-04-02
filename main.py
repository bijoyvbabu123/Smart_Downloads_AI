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


def initial_scan(processor: Processor):
    print("Performing initial scan of Downloads directory...")
    count = 0
    for entry in DOWNLOADS_DIR.iterdir():
        if entry.is_file():
            processor.process_file(str(entry))
            count += 1
    print(f"Initial scan completed. Processed {count} files.")


def reprocess_all(processor: Processor):
    print("Reprocessing all files due to new category detection...")
    count = 0
    for entry in DOWNLOADS_DIR.iterdir():
        if entry.is_file():
            processor.process_file(str(entry))
            count += 1
    print(f"Reprocessing completed. Processed {count} files.")


def main():
    print("Initializing AI Downloads Organizer...")
    setup_directories()

    db = DBManager()
    processor = Processor(db)

    initial_scan(processor)

    observer, handler = start_monitor(processor)
    print("Monitoring Downloads folder for changes...")

    print("Ready. Type search queries to find downloaded files. Type 'exit' to quit.")
    try:
        while True:
            if handler.should_reprocess:
                reprocess_all(processor)
                handler.should_reprocess = False

            sys.stdout.flush()
            query = input("> ")
            if query.strip().lower() in ["exit", "quit"]:
                break

            if not query.strip():
                continue

            filepath = db.search(query)
            if filepath:
                print(f"Match found! Exact location: {filepath}")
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
