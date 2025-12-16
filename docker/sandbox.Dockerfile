# Sandbox Docker image for isolated code execution
# Used to run student code tests in isolation
FROM python:3.11-slim

WORKDIR /submission

# Install testing tools and dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && pip install --no-cache-dir \
    pytest \
    pytest-json-report \
    pytest-timeout \
    pytest-cov \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 sandbox
USER sandbox

# Set resource limits via entry point
ENTRYPOINT ["pytest", "--tb=short", "--json-report", "--json-report-file=/tmp/report.json"]
