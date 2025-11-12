FROM python:3.12-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && \
    rm -rf /var/lib/apt/lists/*

# Copy app
COPY pyproject.toml .
COPY src ./src

# Install
RUN pip install --upgrade pip && pip install .

# Default entry
ENTRYPOINT ["telemetry"]
CMD ["--help"]
