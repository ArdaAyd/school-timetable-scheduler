# Backend image. Uses uv for fast, reproducible installs.
FROM python:3.12-slim

# Copy the uv binary from its official image (no pip bootstrap needed).
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# 1) Install dependencies first (cached layer). uv.lock is optional at first build.
COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project

# 2) Copy source and install the project itself.
COPY . .
RUN uv sync --no-dev

EXPOSE 8000
CMD ["uvicorn", "scheduler.main:app", "--host", "0.0.0.0", "--port", "8000"]
