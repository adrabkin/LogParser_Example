FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the client code
COPY client/ ./client/

# Copy the main entry point
COPY main.py .

# Mount point for shared logs
VOLUME ["/shared-logs"]

# Run the main entry point
CMD ["python", "main.py"]

