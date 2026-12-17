# syntax=docker/dockerfile:1
# Aruuz Nigar with the Studio frontend, built from this checkout.
#
#   docker build -t aruuz-nigar .
#   docker run --rm -p 5000:5000 aruuz-nigar
#
# Then open http://localhost:5000/studio (the classic app stays at /).
# Dockerfile.main is the other image: it pulls the source from git at start.

# ---- 1. build the React studio --------------------------------------------
FROM node:22-alpine AS studio
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
# vite writes to ../web/static/studio
RUN mkdir -p /src/web/static && npm run build

# ---- 2. Python runtime ----------------------------------------------------
FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    GUNICORN_WORKERS=2 \
    GUNICORN_THREADS=4

RUN apt-get update \
    && apt-get install -y --no-install-recommends tini curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN pip install --no-cache-dir "Flask>=2.3" "gunicorn>=21"

COPY app.py ./
COPY aruuz/ aruuz/
COPY web/ web/
COPY scripts/precompute_ghalib.py scripts/
# replace any stale local build with the fresh one
RUN rm -rf web/static/studio
COPY --from=studio /src/web/static/studio web/static/studio

# Scan Ghalib's divan once at build time so every ghazal page is served
# from disk; the cache is keyed by the engine, so stale scans are rebuilt.
RUN python scripts/precompute_ghalib.py --jobs 4 \
    && useradd --create-home --uid 10001 aruuz \
    && mkdir -p /app/logs \
    && chown -R aruuz:aruuz /app/aruuz/data /app/logs
USER aruuz

EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD curl -fsS http://127.0.0.1:5000/heartbeat || exit 1

ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:5000 --workers ${GUNICORN_WORKERS} --threads ${GUNICORN_THREADS} --timeout 120 app:app"]
