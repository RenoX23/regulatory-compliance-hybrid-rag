# Build stage with Python 3.11 slim
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    PORT=7860

# Install OS dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Create non-root user for Hugging Face Spaces compatibility
RUN useradd -m -u 1000 user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# Install Python dependencies
COPY --chown=user:user requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY --chown=user:user . .

# Ensure data directories exist and are owned by user
RUN mkdir -p /app/data/raw /app/data/chroma_db /app/data/bm25 /app/eval/reports && \
    chown -R user:user /app

# Switch to non-root user
USER user

# Pre-generate corpus and index if not present
RUN python -m src.run_indexing

# Build the shared official-source vectors once during image construction.
RUN python -c "from src.api import get_official_index; get_official_index('all')"

# Expose the API and research interface
EXPOSE 7860

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f "http://localhost:${PORT:-7860}/" || exit 1

# Launch the API and research interface
CMD ["sh", "-c", "exec uvicorn src.api:app --host 0.0.0.0 --port \"${PORT:-7860}\""]
