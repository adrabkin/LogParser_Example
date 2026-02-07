#!/usr/bin/env python3
"""Main entry point for the log parser client."""

import os
import sys
import time
import logging
from pathlib import Path

from client.log_parser import parse_log_file, submit_to_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def main():
    log_directory = os.getenv("LOG_DIRECTORY", "/shared-logs")
    service_url = os.getenv("LOG_SERVICE_URL", "http://localhost:5000")
    check_interval = float(os.getenv("CHECK_INTERVAL", "5.0"))
    run_mode = os.getenv("RUN_MODE", "once").lower()

    log_path = Path(log_directory)
    if not log_path.exists() or not log_path.is_dir():
        logger.error(f"Error: {log_directory} is not a valid directory")
        return

    logger.info(f"Log directory: {log_directory}")
    logger.info(f"Service URL: {service_url}")
    logger.info(f"Run mode: {run_mode}")
    if run_mode == "continuous":
        logger.info(f"Check interval: {check_interval} seconds")
    
    # TODO: Add signal handling for graceful shutdown (SIGTERM, SIGINT)
    # Would allow clean exit and proper resource cleanup in production/Kubernetes environments
    
    # TODO: Add metrics collection (Prometheus/StatsD) for operational visibility
    # Metrics to track: files_processed, entries_submitted, errors_total, processing_latency
    
    # TODO: Track processed files to avoid reprocessing in continuous mode
    # Current behavior: In continuous mode, files are reprocessed every iteration
    # Solutions to consider for production:
    #   1. Track (filename, mtime, size) - Simple, detects file changes
    #   2. Hash file contents (MD5/SHA256) - Robust change detection
    #   3. Maintain byte offset per file - True streaming like 'tail -f'
    # Note: Default "once" mode avoids this issue by exiting after first iteration
    
    while True:
        log_files = list(log_path.glob("*.log"))
        
        for log_file in log_files:
            try:
                parsed_data = parse_log_file(str(log_file))
                
                if parsed_data:
                    success = submit_to_service(service_url, parsed_data)
                    if success:
                        logger.info(f"Successfully submitted {len(parsed_data)} entries from {log_file.name}")
                    else:
                        logger.error(f"Failed to submit data from {log_file.name}")
            except Exception as e:
                logger.error(f"Error processing {log_file.name}: {str(e)}")
        
        # Exit after one iteration if run_mode is "once"
        if run_mode == "once":
            logger.info("Single run complete, exiting")
            break
            
        time.sleep(check_interval)


if __name__ == "__main__":
    main()
