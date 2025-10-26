FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY forwarder.py .

# Create volume for session persistence
VOLUME ["/app/sessions"]

# Run the forwarder
CMD ["python", "forwarder.py"]
