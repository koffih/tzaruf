# Tzaruf - Professional Document Conversion Service
# Multi-stage build for optimal image size

# Stage 1: Builder
FROM python:3.11-slim as builder

# Install system dependencies for building
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml poetry.lock ./

# Install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-dev --no-root

# Stage 2: Runtime
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # OCR dependencies
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-fra \
    tesseract-ocr-deu \
    tesseract-ocr-spa \
    # Image processing
    libpoppler-cpp-dev \
    poppler-utils \
    # HTML to PDF
    wkhtmltopdf \
    # General utilities
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 tzaruf && \
    mkdir -p /app /data && \
    chown -R tzaruf:tzaruf /app /data

# Set working directory
WORKDIR /app

# Copy Python dependencies from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --chown=tzaruf:tzaruf src/ ./src/
COPY --chown=tzaruf:tzaruf README.md LICENSE ./

# Switch to non-root user
USER tzaruf

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Default command (can be overridden)
CMD ["python", "-m", "tzaruf.cli"]

# Metadata
LABEL maintainer="Tzaruf Contributors"
LABEL description="Professional-grade document conversion and PDF merging service"
LABEL version="0.1.0"

