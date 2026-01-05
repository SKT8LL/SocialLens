# Multi-stage Dockerfile using system install for stability
FROM python:3.10-slim-bullseye AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
# Export lockfile to requirements.txt
RUN uv export --frozen --format=requirements-txt > requirements.txt

# Final Stage
FROM python:3.10-slim-bullseye
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app

# Copy requirements
COPY --from=builder /app/requirements.txt .

# Install dependencies into system python
# We utilize uv for fast installation
RUN uv pip install --system --no-cache -r requirements.txt

# Pre-download models
COPY scripts/download_models.py ./scripts/
RUN python scripts/download_models.py

# Copy application code
COPY . .

# Clean up uv to save a bit of space (optional, but good practice)
# RUN rm /bin/uv

ENV PYTHONUNBUFFERED=1
EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
