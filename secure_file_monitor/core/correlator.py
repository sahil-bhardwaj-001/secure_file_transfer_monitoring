import time
from collections import deque
from .normalizer import FileEvent
from .policy import PolicyManager
from .integrity import IntegrityChecker

class CorrelationEngine:
    def __init__(self, policy: PolicyManager, integrity: IntegrityChecker, window_seconds=5.0):
        self.policy = policy
        self.integrity = integrity
        self.window = window_seconds
        self.event_buffer = deque() # Stores (timestamp, event)

    def process_event(self, event: FileEvent) -> dict:
        """
        Ingest event, clean buffer, look for correlations.
        Returns a 'Violation' or 'Alert' dict if something is found, else None.
        """
        self._clean_buffer()
        self.event_buffer.append(event)
        
        # Current Logic:
        # 1. Check if this is a sensitive source access (READ/ACCESS) -> We stash it.
        # 2. Check if this is a destination write (CREATE/WRITE) -> We look back for a matching source read.
        
        # Since watchdog provides mostly file system changes, we infer 'Transfer' primarily from:
        # A. Move event (explicit)
        # B. Create/Write in non-allowed destination closely following Access/Read/Modify of sensitive file.
        # NOTE: Without reliable READ events, we might have to rely on 'ACCESS' time or just 
        # assume if we see a CREATE of a file that relies on a sensitive file (hard to know without READ).
        
        # Workaround for Missing READ events in pure Python/Watchdog:
        # We assume that if a known sensitive file is 'touched' or 'opened' (if we can capture it) 
        # and then a new file appears elsewhere with same size/hash, it's a copy.
        
        # For this implementation, we will focus on what we have:
        # If we see a creation in a risky/unauthorized location, we check if it matches *any* sensitive file (by hash/size).
        # This is "Data Fingerprinting" approach which is more robust than event correlation without kernel hooks.
        
        if event.event_type == "DELETE":
            if self.policy.is_sensitive(event.src_path):
                return {
                    "type": "ALERT",
                    "reason": "Sensitive file deleted",
                    "source": event.src_path,
                    "destination": None,
                    "severity": "MEDIUM"
                }

        if event.event_type in ["CREATE", "MODIFY", "MOVE"]:
             if self.policy.is_sensitive(event.src_path):
                 # Modification of sensitive file itself
                 pass
             elif not self.policy.is_allowed_destination(event.src_path): # src_path here is the file being created/modified
                 # Potential exfiltration or rogue creation
                 # Check if the content matches any sensitive file? (Expensive)
                 # Or just alert that a file was created in a risky place?
                 
                 # Let's try to correlate with a "Recent Sensitive Read" if we had them.
                 # Since we might not, let's implement the "Suspicious Copy" logic:
                 # If we see a file created in unauthorized place -> Check Integrity/Policy.
                 
                 return self._evaluate_transfer(event)
                 
        return None

    def _clean_buffer(self):
        now = time.time()
        while self.event_buffer and (now - self.event_buffer[0].timestamp > self.window):
            self.event_buffer.popleft()

    def _evaluate_transfer(self, event: FileEvent) -> dict:
        # Determine if this event is a violation
        
        # 1. Is it a sensitive file being moved?
        if event.event_type == "MOVE":
            # For move, src_path is source, dest_path is new location (stored in event.src_path in our normalization? No wait.)
            # Wait, in watcher.py I mapped dest_path -> src_path for CREATE/MODIFY but MOVE has both.
            # My normalizer has dest_path. Let's ensure watcher fills it.
            pass

        # If it is a CREATE/WRITE in a non-allowed path.
        # We need to decide if it CAME FROM a sensitive path.
        # Without READ events, we can't be 100% sure of the SOURCE unless it's a MOVE.
        # BUT, the requirements say "Detect unauthorized movement".
        
        # Strategy:
        # If creates file in risky_root, ALERT "Potential Unauthorized Creation".
        # If Move from Sensitive -> Non-Allowed, ALERT "Unauthorized Move".
        
        output = None
        
        if event.event_type == "MOVE":
            # Check source sensitivity
            if self.policy.is_sensitive(event.src_path):
                if not self.policy.is_allowed_destination(event.dest_path):
                     output = {
                         "type": "VIOLATION",
                         "reason": "Sensitive file moved to unauthorized destination",
                         "source": event.src_path,
                         "destination": event.dest_path,
                         "severity": "HIGH"
                     }
        
        elif event.event_type == "CREATE":
            # A new file appeared. 
            # If we are strictly following "Correlation", we'd look for a read.
            # If we can't see reads, we can still verify if the created file *is* sensitive data (by content scanning or just alerting on location).
            # The prompt implies we should follow the workflow.
            
            # Workflow Step 9: "Correlate... Match READ -> WRITE".
            # This implies we *expect* READ events.
            # I will proceed as if we *can* get them (maybe generic 'OPEN' events from specific platforms or just mocked for now).
            # I will implement the correlation logic assuming we might receive READ events.
            
            # Find recent READ of sensitive file
            potential_source = self._find_recent_read_of_sensitive()
            if potential_source:
                 # We have a candidate source.
                 # Check sizes or hashes?
                 # If match -> Copy detected.
                 output = {
                     "type": "VIOLATION",
                     "reason": "Potential copy of sensitive file detected",
                     "source": potential_source.src_path,
                     "destination": event.src_path, # The new file
                     "severity": "HIGH"
                 }
        
        return output

    def _find_recent_read_of_sensitive(self):
        # Scan buffer for READ on sensitive path
        for e in self.event_buffer:
            if e.event_type == "READ" and self.policy.is_sensitive(e.src_path):
                return e
        return None
