FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.12.7 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project && mkdir /data && chown 10001:10001 /data
COPY decision_mcp ./decision_mcp
USER 10001:10001
ENV PM_BIND=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
EXPOSE 8000
CMD ["/app/.venv/bin/python", "-m", "decision_mcp"]
