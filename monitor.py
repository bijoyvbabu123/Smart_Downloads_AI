import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from processor import Processor
from config import DOWNLOADS_DIR, CATEGORIES_DIR
from pathlib import Path


class DownloadsHandler(FileSystemEventHandler):
    def __init__(self, processor: Processor):
        self.processor = processor
        self.should_reprocess = False

    def on_created(self, event):
        path = Path(event.src_path)

        if event.is_directory:
            # Check if directory is created inside _CATEGORIES_
            if path.parent == CATEGORIES_DIR:
                if path.name not in ["_chroma_db_data", "unknown"]:
                    print(
                        f"New category folder detected: {path.name}. Will trigger reprocessing on next tick."
                    )
                    self.should_reprocess = True
            return

        # Not a directory, file event
        try:
            path.relative_to(CATEGORIES_DIR)
            return  # inside categories, ignore
        except ValueError:
            pass  # outside categories, proceed

        # It's in Downloads directly
        if path.parent == DOWNLOADS_DIR:
            # Wait briefly to ensure file download ends. In a real system you'd handle IN_CLOSE_WRITE.
            time.sleep(1)
            self.processor.process_file(str(path))

    def on_deleted(self, event):
        path = Path(event.src_path)

        if event.is_directory:
            return

        try:
            path.relative_to(CATEGORIES_DIR)
            return  # inside categories, ignore
        except ValueError:
            pass  # outside categories, proceed

        if path.parent == DOWNLOADS_DIR:
            self.processor.handle_deleted_file(str(path))


def start_monitor(processor: Processor):
    handler = DownloadsHandler(processor)
    observer = Observer()
    observer.schedule(handler, str(DOWNLOADS_DIR), recursive=True)
    observer.start()
    return observer, handler
