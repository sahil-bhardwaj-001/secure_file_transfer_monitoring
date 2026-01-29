import time
from typing import Callable
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent

from .normalizer import EventNormalizer, EventType

class MonitorHandler(FileSystemEventHandler):
    def __init__(self, callback: Callable):
        self.callback = callback

    def on_moved(self, event):
        # We treat moves as separate delete/create or just a move event depending on logic
        # For simplicity in this logic, we normalize to simple events or keep specific
        # Move is effectively a transfer if across filesystems, or just a rename.
        # We'll normalize to internally tracking 'MOVE' or generic 'WRITE' at dest.
        # But 'MOVE' is explicit.
        # Note: Watchdog move has src_path and dest_path
        
        # In a transfer monitoring context, a move from sensitive to non-sensitive is a transfer.
        fe = EventNormalizer.normalize(EventType.MODIFY, event.dest_path, is_directory=event.is_directory)
        fe.src_path = event.src_path # Special case for move
        fe.event_type = "MOVE"
        self.callback(fe)

    def on_created(self, event):
        fe = EventNormalizer.normalize(EventType.CREATE, event.src_path, is_directory=event.is_directory)
        self.callback(fe)

    def on_deleted(self, event):
        fe = EventNormalizer.normalize(EventType.DELETE, event.src_path, is_directory=event.is_directory)
        self.callback(fe)

    def on_modified(self, event):
        # Modification might be the "WRITE" part of a copy
        fe = EventNormalizer.normalize(EventType.MODIFY, event.src_path, is_directory=event.is_directory)
        self.callback(fe)

    def on_opened(self, event):
        # Treat file open as a potential READ start
        fe = EventNormalizer.normalize(EventType.READ, event.src_path, is_directory=event.is_directory)
        self.callback(fe)

    # Note: Watchdog doesn't easily capture READ events on all platforms reliably without OS-specific hackery (like auditd on Linux or filter drivers on Windows).
    # The 'work.txt' mentions "Capture raw OS events... Windows: created, modified, opened". 
    # Standard watchdog is mostly modification based.
    # To strictly follow 'work.txt' which assumes READ events ("Event type = READ / OPEN"), we might need `adapters` to do the heavy lifting if watchdog falls short.
    # However, for a user-space Python tool without kernel drivers, detecting READ is hard.
    # We will implement what we can with watchdog. 
    # If the user implies we *must* detect READ, we might need a polling mechanism or access time checks, 
    # OR we rely on the OS adapters to provide more granular events if possible.
    # For now, we'll map what watchdog gives us.
    
class FilesystemWatcher:
    def __init__(self, paths_to_watch: list, callback: Callable):
        self.paths = paths_to_watch
        self.callback = callback
        self.observer = Observer()
        self.handler = MonitorHandler(callback)

    def start(self):
        for path in self.paths:
            try:
                self.observer.schedule(self.handler, path, recursive=True)
            except OSError as e:
                print(f"Warning: Could not watch {path}: {e}")
        self.observer.start()

    def stop(self):
        self.observer.stop()
        self.observer.join()
