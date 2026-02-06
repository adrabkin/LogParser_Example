#!/usr/bin/env python3
"""Main entry point for the log parser client."""

import os
import time
from pathlib import Path

from client.log_parser import parse_log_file, submit_to_service


def main():
    log_directory = os.getenv("LOG_DIRECTORY", "/shared-logs")
    service_url = os.getenv("LOG_SERVICE_URL", "http://localhost:5000")
    check_interval = float(os.getenv("CHECK_INTERVAL", "5.0"))

    log_path = Path(log_directory)
    if not log_path.exists() or not log_path.is_dir():
        print(f"Error: {log_directory} is not a valid directory")
        return

    print(f"Log directory: {log_directory}")
    print(f"Service URL: {service_url}")
    print(f"Check interval: {check_interval} seconds")
    
    while True:
        log_files = list(log_path.glob("*.log"))
        
        for log_file in log_files:
            try:
                parsed_data = parse_log_file(str(log_file))
                
                if parsed_data:
                    success = submit_to_service(service_url, parsed_data)
            except Exception as e:
                pass
        
        time.sleep(check_interval)


if __name__ == "__main__":
    main()

