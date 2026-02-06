# Log Parser Client

## Prerequisites

Before starting, ensure you have the following tools installed:

- **Python 3.11+**: [Python Installation Guide](https://www.python.org/downloads/)
- **pip**: Usually comes with Python, but see [pip Installation Guide](https://pip.pypa.io/en/stable/installation/) if needed
- **Docker**: [Docker Installation Guide](https://docs.docker.com/get-docker/)

## Setup

1. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

Run tests:
```bash
python -m unittest discover -s client/tests
```

## Project Structure

```
.
├── README.md
├── QUESTION.md
├── requirements.txt
├── Dockerfile
├── Makefile
├── main.py
├── run_client.sh
├── client/
│   ├── log_parser.py
│   └── tests/
│       └── test_log_parser.py
└── sample_logs/
    └── sample.log
```

## Getting Started

1. Read `QUESTION.md`
2. Implement the functions in `client/log_parser.py`
3. Run tests to verify

## Running with Docker

Build and run:
```bash
make run
```

Set service URL:
```bash
LOG_SERVICE_URL=http://your-service:5000 make run
```


