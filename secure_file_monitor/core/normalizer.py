import time
from dataclasses import dataclass
from typing import Optional

class EventType:
    READ = "READ"
    WRITE = "WRITE"
    CREATE = "CREATE"
    MODIFY = "MODIFY"
    DELETE = "DELETE"
    OPEN = "OPEN" # Explicit open if detectable

@dataclass
class FileEvent:
    event_type: str
    src_path: str
    timestamp: float
    dest_path: Optional[str] = None
    is_directory: bool = False
    size: Optional[int] = None
    process_id: Optional[int] = None
    user: Optional[str] = None
    
    def to_dict(self):
        return {
            "event_type": self.event_type,
            "src_path": self.src_path,
            "dest_path": self.dest_path,
            "timestamp": self.timestamp,
            "is_directory": self.is_directory,
            "size": self.size,
            "process_id": self.process_id,
            "user": self.user
        }

class EventNormalizer:
    @staticmethod
    def normalize(event_type: str, src_path: str, dest_path: str = None, is_directory: bool = False) -> FileEvent:
        return FileEvent(
            event_type=event_type,
            src_path=src_path,
            dest_path=dest_path,
            timestamp=time.time(),
            is_directory=is_directory
        )
