"""Log parser for Apache/Nginx combined log format."""

import re
import json
import logging
import ipaddress
import requests
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# IP address pattern - permissive capture for both IPv4 and IPv6
# IPv4: 192.168.1.1
# IPv6: 2001:4801:7824:102:8bee:6e66:ff10:6aa2 or 2a01:7e00::f03c:91ff:fe70:a4cc
# We use a permissive pattern and validate with ipaddress module
IP_PATTERN = r'[0-9a-fA-F:.]+?'

# Regex pattern for Apache/Nginx combined log format
# Supports both formats:
#   1. Standard: IP - - [TIMESTAMP] "REQUEST" STATUS SIZE "REFERER" "USER_AGENT"
#   2. Simplified: IP [TIMESTAMP] "REQUEST" STATUS SIZE "REFERER" "USER_AGENT"
#
# The "- - " represents two optional fields in Apache logs:
#   - First dash: remote_user (authenticated username, typically "-" if not logged)
#   - Second dash: remote_logname (RFC 1413 identity, almost always "-")
# These fields are often omitted entirely in simplified configurations.
LOG_PATTERN = re.compile(
    rf'^(?P<ip>{IP_PATTERN}) '
    r'(?:- - )?'  # Optional remote_user and remote_logname fields
    r'\[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d+) '
    r'(?P<size>\d+) '
    r'"(?P<referer>[^"]*)" '
    r'"(?P<user_agent>[^"]*)"'
)


def parse_log_line(line: str, line_number: int) -> Optional[Dict]:
    """Parse a single log line.
    
    Supports Apache/Nginx combined log format with or without remote_user fields:
    - Standard: IP - - [timestamp] "request" status size "referer" "user-agent"
    - Simplified: IP [timestamp] "request" status size "referer" "user-agent"
    
    Args:
        line: The log line to parse
        line_number: Line number for error reporting
        
    Returns:
        Dictionary with parsed fields or None if parsing fails
    """
    line = line.strip()
    if not line:
        return None
    
    # Match against combined log pattern (supports both standard and simplified formats)
    match = LOG_PATTERN.match(line)
    
    if not match:
        logger.warning(f"Line {line_number}: Failed to parse log line")
        return None
    
    try:
        # Extract fields
        ip = match.group('ip')
        
        # Validate IP address (IPv4 or IPv6) using ipaddress module
        try:
            ipaddress.ip_address(ip)
        except ValueError:
            logger.warning(f"Line {line_number}: Invalid IP address '{ip}'")
            return None
        
        timestamp = match.group('timestamp')
        method = match.group('method')
        path = match.group('path')
        status_code = int(match.group('status'))
        size = int(match.group('size'))
        referer = match.group('referer')
        user_agent = match.group('user_agent')
        
        # Convert "-" referer to null
        if referer == "-":
            referer = None
        
        return {
            'ip': ip,
            'timestamp': timestamp,
            'method': method,
            'path': path,
            'status_code': status_code,
            'size': size,
            'referer': referer,
            'user_agent': user_agent
        }
    except (ValueError, AttributeError) as e:
        logger.warning(f"Line {line_number}: Error extracting fields: {str(e)}")
        return None


def parse_log_file(filepath: str) -> List[Dict]:
    """Parse a log file and return structured log data.

    Returns a list of parsed log entries, each containing:
    ip, timestamp, method, path, status_code, size, referer, user_agent
    
    Args:
        filepath: Path to the log file
        
    Returns:
        List of dictionaries with parsed log entries
    """
    # TODO: For very large files (>1GB), consider streaming/generator approach
    # Current implementation loads all entries in memory - could use yield for memory efficiency
    
    parsed_entries = []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line_number, line in enumerate(f, 1):
                entry = parse_log_line(line, line_number)
                if entry:
                    parsed_entries.append(entry)
        
        logger.info(f"Parsed {len(parsed_entries)} entries from {filepath}")
        return parsed_entries
        
    except FileNotFoundError:
        logger.error(f"File not found: {filepath}")
        return []
    except PermissionError:
        logger.error(f"Permission denied: {filepath}")
        return []
    except Exception as e:
        logger.error(f"Error reading file {filepath}: {str(e)}")
        return []


def submit_to_service(url: str, data: List[Dict], submission_format: str = 'json') -> bool:
    """Submit parsed log data to the log service.
    
    Args:
        url: Base URL of the service (e.g., "http://localhost:5000")
        data: List of parsed log entries
        submission_format: Submission format - 'json' (default) or 'jsonl'
        
    Returns:
        True on success (200 OK), False otherwise
    """
    # TODO: Add batching support for very large datasets (e.g., >10k entries)
    # Consider chunking into smaller batches to prevent memory issues and respect API rate limits
    
    if not data:
        logger.debug("No data to submit (empty list is a successful no-op)")
        return True
    
    # Construct endpoint URL
    endpoint = f"{url}/logs"
    
    try:
        if submission_format.lower() == 'jsonl':
            # JSONL format: one JSON object per line
            body = '\n'.join(json.dumps(entry) for entry in data)
            headers = {'Content-Type': 'application/x-ndjson'}
        else:
            # JSON array format (default)
            body = json.dumps(data)
            headers = {'Content-Type': 'application/json'}
        
        logger.debug(f"Submitting {len(data)} entries to {endpoint} as {submission_format}")
        
        response = requests.post(
            endpoint,
            data=body,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            # Verify response contains expected status
            try:
                response_data = response.json()
                if response_data.get('status') == 'ok':
                    logger.debug(f"Successfully submitted {len(data)} entries")
                    return True
                else:
                    logger.warning(f"Unexpected response: {response_data}")
                    return False
            except json.JSONDecodeError:
                logger.warning("Response is not valid JSON")
                return False
        else:
            logger.error(f"Service returned status {response.status_code}: {response.text}")
            return False
    
    # TODO: Add retry logic with exponential backoff for transient failures
    # Would improve reliability during temporary service issues or network blips
    # Consider: max_retries=3, backoff_factor=2, retry on 5xx and connection errors
            
    except requests.exceptions.ConnectionError:
        logger.error(f"Connection error: Could not connect to {endpoint}")
        return False
    except requests.exceptions.Timeout:
        logger.error(f"Timeout: Request to {endpoint} timed out")
        return False
    except requests.exceptions.RequestException as e:
        logger.error(f"Request error: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error submitting data: {str(e)}")
        return False


# Future extensions (not required for take-home)
def watch_directory(path: str, callback) -> None:
    """Watch a directory for new/modified log files."""
    raise NotImplementedError


def run_continuous(directory: str, service_url: str) -> None:
    """Continuously monitor logs and submit to service."""
    raise NotImplementedError


