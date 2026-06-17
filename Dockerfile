# Multi-stage Dockerfile for RealityCompiler MCP Server
# Build: docker build -t ghcr.io/owner/reality-compiler:latest .
# Run: docker run -p 8000:8000 ghcr.io/owner/reality-compiler:latest

# =============================================================================
# Build stage
# =============================================================================
FROM python:3.12-slim AS builder

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy dependency files first for better caching
COPY pyproject.toml README.md ./
COPY reality_compiler/ ./reality_compiler/

# Install package in development mode
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -e ".[dev]"

# =============================================================================
# Runtime stage
# =============================================================================
FROM python:3.12-slim AS runtime

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set working directory
WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --chown=appuser:appuser reality_compiler/ ./reality_compiler/
COPY --chown=appuser:appuser pyproject.toml README.md ./

# Create data directory for SQLite
RUN mkdir -p /app/data && chown appuser:appuser /app/data

# Switch to non-root user
USER appuser

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    REALITY_DB_PATH=/app/data/reality_state.db \
    PYTHONPATH=/app

# Expose MCP server port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import reality_compiler; print('OK')" || exit 1

# Entry point
ENTRYPOINT ["qrft-mcp"]