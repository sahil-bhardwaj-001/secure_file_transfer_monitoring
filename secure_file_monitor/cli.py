import argparse
import yaml
import sys
import os
from .core.engine import MonitoringEngine

def load_config(path):
    if not os.path.exists(path):
        print(f"Error: Config file {path} not found.")
        sys.exit(1)
    with open(path, 'r') as f:
        return yaml.safe_load(f)

def start_monitor(args):
    config = load_config(args.config)
    engine = MonitoringEngine(config)
    engine.start()

def main():
    parser = argparse.ArgumentParser(description="Secure File Transfer Monitoring System")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Monitor command
    monitor_parser = subparsers.add_parser("monitor", help="Monitoring commands")
    monitor_subs = monitor_parser.add_subparsers(dest="subcommand", help="Monitor actions")
    
    start_parser = monitor_subs.add_parser("start", help="Start monitoring")
    start_parser.add_argument("--config", default="config.yaml", help="Path to configuration file")

    args = parser.parse_args()

    if args.command == "monitor" and args.subcommand == "start":
        start_monitor(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
