from datetime import datetime
import json

class AlertDispatcher:
    def __init__(self, config):
        self.config = config
        self.min_severity = config['alerts'].get('min_severity', 'low')

    def dispatch(self, alert_data: dict):
        """
        Send alert to configured channels.
        """
        if not alert_data:
            return

        severity = alert_data.get('severity', 'INFO')
        
        # Console output
        if self.config['alerts'].get('console_output', True):
            timestamp = datetime.now().isoformat()
            message = f"[{timestamp}] [{severity}] {alert_data['reason']} | Src: {alert_data.get('source')} -> Dst: {alert_data.get('destination')}"
            print(message)

        # Could add email/webhook dispatch here
