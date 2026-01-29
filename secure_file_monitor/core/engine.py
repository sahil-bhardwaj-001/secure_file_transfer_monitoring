import time
from .watcher import FilesystemWatcher
from .normalizer import FileEvent
from .correlator import CorrelationEngine
from .policy import PolicyManager
from .integrity import IntegrityChecker
from ..alerts.dispatcher import AlertDispatcher
from ..reporting.logger import JSONLogger

class MonitoringEngine:
    def __init__(self, config):
        self.config = config
        self.policy = PolicyManager(config)
        self.integrity = IntegrityChecker(
            check_algorithm=config['integrity'].get('hash_algorithm', 'sha256'),
            max_size_mb=config['integrity'].get('max_file_size_mb', 100)
        )
        self.correlator = CorrelationEngine(self.policy, self.integrity, window_seconds=config['correlation'].get('window_seconds', 5.0))
        self.dispatcher = AlertDispatcher(config)
        self.logger = JSONLogger(config)
        
        # Setup watchers
        # Watch sensitive paths AND risky roots
        paths_to_watch = []
        paths_to_watch.extend([str(p) for p in self.policy.sensitive_paths])
        paths_to_watch.extend([str(p) for p in self.policy.risky_roots])
        
        # Deduplicate paths
        paths_to_watch = list(set(paths_to_watch))
        
        self.watcher = FilesystemWatcher(paths_to_watch, self.handle_event)
        self.running = False

    def start(self):
        print("Starting Secure File Monitor Engine...")
        print(f"Watching {len(self.watcher.paths)} paths.")
        self.running = True
        self.watcher.start()
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        print("Stopping engine...")
        self.running = False
        self.watcher.stop()

    def handle_event(self, event: FileEvent):
        # 1. Log raw event (optional, maybe too noisy)
        self.logger.log_event(event.to_dict()) 
        
        # 2. Correlate
        alert = self.correlator.process_event(event)
        
        if alert:
            # 3. Alert & Log Violation
            self.dispatcher.dispatch(alert)
            self.logger.log_event(alert)
