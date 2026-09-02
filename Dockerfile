# syntax=docker/dockerfile:1

# ============================================================
# STAGE 1: Builder
# ============================================================
# Why a separate build stage: compiling mysqlclient and other
# packages needs gcc, mysql dev headers, etc. Those build tools
# add ~200-300MB and are a security liability if left in the
# final image (bigger attack surface, more CVEs to patch).
# We install everything here, then copy only the *installed
# packages* into a clean final image — build tools never ship.
FROM python:3.12-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt


# ============================================================
# STAGE 2: Runtime (this is what actually ships)
# ============================================================
FROM python:3.12-slim

# Only the RUNTIME mysql library, not the dev/build headers —
# this alone keeps the final image much smaller than installing
# default-libmysqlclient-dev here too.
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-mysql-client \
    libmariadb3 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Run as a non-root user. If the app is ever compromised
# (dependency vulnerability, etc.), the attacker doesn't get
# root inside the container. Basic, standard hardening step.
RUN groupadd -r django && useradd -r -g django django

WORKDIR /app

# Copy installed Python packages from the builder stage
COPY --from=builder /root/.local /home/django/.local
ENV PATH=/home/django/.local/bin:$PATH
ENV PYTHONPATH=/home/django/.local/lib/python3.12/site-packages

# Copy application code
COPY --chown=django:django . .

# Python-specific runtime behaviour:
# PYTHONDONTWRITEBYTECODE - don't write .pyc files (container is ephemeral anyway)
# PYTHONUNBUFFERED - flush stdout/stderr immediately, don't buffer.
#   This one matters a lot for ECS/CloudWatch: if output is buffered,
#   your logs show up late or in the wrong order in CloudWatch.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Tells the app it's running in a container (see settings.py —
# used to switch logging from local files to stdout-only, since
# writing logs to the container's local disk is pointless: that
# disk disappears the moment the container restarts).
ENV RUNNING_IN_CONTAINER=1

RUN mkdir -p /app/staticfiles /app/media && chown -R django:django /app

USER django

# collectstatic only needs settings to LOAD, it never touches the
# database — so these placeholder values are safe here. They exist
# only for this one build step, never get baked into the final
# image's runtime environment (that's how RUN VAR=value works),
# and real values always come from .env (local) or ECS task
# definition secrets (production).
RUN SECRET_KEY="build-time-placeholder-not-real" \
    DB_PASSWORD="build-time-placeholder-not-real" \
    python manage.py collectstatic --noinput

EXPOSE 8000

# ECS/ALB use this to know if the container is actually healthy,
# not just "process is running". Matches the /health/ endpoint
# added to the Django app (see common/views.py).
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

# 3 workers is a starting point for a small/medium ECS task
# (e.g. 0.5-1 vCPU). Formula people commonly use: (2 x vCPU) + 1.
# Adjust to match whatever CPU size you give the ECS task.
CMD ["gunicorn", "IES_Application.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "60", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]