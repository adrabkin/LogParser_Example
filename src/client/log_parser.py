"""Log parser for Apache/Nginx combined log format."""


def parse_log_file(filepath: str) -> list:
    """Parse a log file and return structured log data.

    Returns a list of parsed log entries, each containing:
    ip, timestamp, method, path, status_code, size, referer, user_agent
    """
    # TODO: Implement this
    pass


def submit_to_service(url: str, data: list) -> bool:
    """Submit parsed log data to the log service."""
    # TODO: Implement this
    pass


# Future extensions (not required for take-home)
def watch_directory(path: str, callback) -> None:
    """Watch a directory for new/modified log files."""
    raise NotImplementedError


def run_continuous(directory: str, service_url: str) -> None:
    """Continuously monitor logs and submit to service."""
    raise NotImplementedError

