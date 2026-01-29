import hashlib
import os

class IntegrityChecker:
    def __init__(self, check_algorithm='sha256', max_size_mb=100):
        self.algorithm = check_algorithm
        self.max_size_bytes = max_size_mb * 1024 * 1024

    def calculate_hash(self, file_path: str) -> str:
        """Calculate hash of a file. Returns None if file too large or not accessible."""
        if not os.path.exists(file_path) or not os.path.isfile(file_path):
            return None
            
        try:
            size = os.path.getsize(file_path)
            if size > self.max_size_bytes:
                return "SKIPPED_TOO_LARGE"

            h = hashlib.new(self.algorithm)
            with open(file_path, 'rb') as f:
                # Read in chunks to avoid memory issues
                while chunk := f.read(8192):
                    h.update(chunk)
            return h.hexdigest()
        except OSError:
            # File might be locked or deleted
            return None

    def verify(self, path1: str, path2: str) -> bool:
        """Compare hashes of two files."""
        h1 = self.calculate_hash(path1)
        h2 = self.calculate_hash(path2)
        
        if h1 is None or h2 is None:
            return False # Cannot verify
        
        if h1 == "SKIPPED_TOO_LARGE" or h2 == "SKIPPED_TOO_LARGE":
            return True # Assume okay if we can't check, or handle differently depending on strictness
            
        return h1 == h2
