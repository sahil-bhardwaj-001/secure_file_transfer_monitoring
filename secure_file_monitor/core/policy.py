import os
import pathlib
from typing import List, Dict, Any

class PolicyManager:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.sensitive_paths = [pathlib.Path(p).resolve() for p in config['monitoring'].get('sensitive_paths', []) if os.path.exists(p)]
        self.allowed_destinations = [pathlib.Path(p).resolve() for p in config['monitoring'].get('allowed_destinations', [])]
        self.risky_roots = self._load_risky_roots()
        
    def _load_risky_roots(self) -> List[pathlib.Path]:
        import platform
        os_name = platform.system().lower()
        roots = self.config['monitoring'].get('risky_roots', {}).get(os_name, [])
        return [pathlib.Path(p).resolve() for p in roots if os.path.exists(p)]

    def is_sensitive(self, path: str) -> bool:
        """Check if a file path involves a sensitive directory."""
        try:
            p = pathlib.Path(path).resolve()
            for sensitive in self.sensitive_paths:
                # Check if path is inside sensitive directory or is the sensitive directory
                if str(p).startswith(str(sensitive)):
                    return True
        except Exception:
            return False
        return False

    def is_allowed_destination(self, path: str) -> bool:
        """Check if a destination is in the allowlist."""
        try:
            p = pathlib.Path(path).resolve()
            for allowed in self.allowed_destinations:
                if str(p).startswith(str(allowed)):
                    return True
        except Exception:
            return False
        return False
        
    def is_risky_location(self, path: str) -> bool:
        """Check if path is in a known risky location (external drives, etc)."""
        try:
            p = pathlib.Path(path).resolve()
            for root in self.risky_roots:
                if str(p).startswith(str(root)):
                    return True
        except Exception:
            return False
        return False
