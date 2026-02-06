# Take Home Question: Log Parser Client

## Problem Statement

You need to implement a client application that can parse log files and submit structured data to a receiving service. The logs are in Apache/Nginx combined log format.

## Log Format

The log entries follow the Apache/Nginx combined log format:

```
192.168.1.1 [01/Jan/2025:00:00:00 +0000] "GET / HTTP/1.1" 200 9284 "-" "Mozilla/5.0 ..."
```

## Tasks

### 1. Implement `parse_log_file()`

Parse a log file and extract structured data from each log line. Each line contains:
IP address, timestamp, HTTP method/path, status code, response size, referer, and user agent.

Return a list of parsed log entries.

### 2. Implement `submit_to_service()`

Submit the parsed log data to the REST API endpoint. POST JSON to the service URL and return `True` on success, `False` otherwise.

### 3. API Specification

**Endpoint:** `POST /logs`

**Request Body:**
The service expects a JSON array of log entries:
```json
[
    {
        "ip": "192.168.1.1",
        "timestamp": "15/Jan/2025:14:30:00 +0000",
        "method": "GET",
        "path": "/api/users",
        "status_code": 200,
        "size": 1234,
        "referer": null,
        "user_agent": "Mozilla/5.0 ..."
    }
]
```

The service also accepts JSONL format (one JSON object per line).

**Response:** `200 OK` with `{"status": "ok"}` on success

## Expected Deliverable

1. Implement `parse_log_file()` to parse log lines into structured data
2. Implement `submit_to_service()` to POST JSON data to a REST endpoint
3. Ensure all tests pass
4. Commit your work to the repository

## Timeframe

The goal is to complete this in **1-2 hours**. This is not intended to be arduous—we want you to start on something that we will build upon in the live interview sessions.

## Notes

See `sample_logs/sample.log` for example log entries.

The initial implementation in `main.py` appears to work but may contain some additional bugs that you may want to work out.

