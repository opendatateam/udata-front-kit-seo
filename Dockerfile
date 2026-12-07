FROM ghcr.io/astral-sh/uv:python3.15-trixie-slim

ENV UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# install dependencies first so this layer is cached when only the code changes
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY . /app

ENV PATH="/app/.venv/bin:$PATH"

CMD ["python", "./generate.py"]
