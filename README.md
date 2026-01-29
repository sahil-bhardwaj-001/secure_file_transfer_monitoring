# Secure File Transfer Monitoring System

A cross-platform, Python-based, CLI-driven filesystem monitoring system designed to detect unauthorized file movement and integrity violations.

## Requirements

- Python 3.8+
- Dependencies: `watchdog`, `pyyaml`

## Installation & Usage

This tool is designed to automatically handle its own setup (dependencies, virtual environment) when you run the start script.

### 1. Clone the repository
```bash
git clone <repo_url>
cd Secure_File_Transfer_Monitoring_System
```

### 2. Run the Tool (OS Specific)

**Linux & macOS:**
Run the shell script. It will automatically check for dependencies, create a virtual environment, and install everything needed before starting the tool.
```bash
chmod +x run_monitor.sh
./run_monitor.sh
```

**Windows:**
Double-click `run_monitor.bat` or run it from the Command Prompt. It will automatically set up the Python environment and install dependencies before starting.
```cmd
run_monitor.bat
```

> **Note:** The first run will take a few seconds longer as it sets up the environment. Subsequent runs will be instant.

## Configuration Guide

The behavior of the monitor is controlled by `secure_file_monitor/config.yaml`. You can edit this file to customize what is protected.

### 1. Defining Sensitive Data
Add paths to folders you want to protect under `sensitive_paths`.
```yaml
monitoring:
  sensitive_paths:
    - /home/user/top_secret_project
    - /var/www/sensitive_config
```

### 2. Whitelisting Destinations
Add safe locations where files are allowed to go (e.g., backup drives) under `allowed_destinations`.
```yaml
  allowed_destinations:
    - /mnt/backup_drive
    - /home/user/public_share
```

### 3. Monitoring Risky Locations
Define where unauthorized copies might go (like USB drives or network mounts) under `risky_roots`. You can add specific drive letters or mount points.
```yaml
  risky_roots:
    linux:
      - /mnt
      - /media
    windows:
      - E:
      - F:
```

### 4. Adjusting Performance
- **Large Files:** If you are monitoring huge files (e.g., 2GB+), increase `max_file_size_mb` in the `integrity` section to avoid skipping checks.
- **Correlation Window:** Increase `window_seconds` if network transfers are slow.

## Architecture

- **Core**: Watcher, Normalizer, Correlator, Engine.
- **Alerts**: Dispatches violations to console/logs.
- **Reporting**: Logs all events to JSON Lines format.

## verification
Logs are written to `sfm_events.jsonl` by default.
Violations are printed to console.
