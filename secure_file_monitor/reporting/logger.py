import json
import logging
import os
from datetime import datetime

class JSONLogger:
    def __init__(self, config):
        self.log_file = config['logging'].get('log_file', 'sfm_events.jsonl')
        # Ensure log file exists or can be written
        
    def log_event(self, event_data: dict):
        """Log raw event or alert to JSON file"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "data": event_data
        }
        
        try:
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            print(f"Error writing log: {e}")

class AuditReport:
    # Placeholder for generating reports on demand
    pass
