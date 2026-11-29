# Dockerfile — build a reproducible image that runs the Task API.
FROM python:3.11-slim

# Unbuffered output -> logs appear immediately; no .pyc files in the image.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Copy ONLY requirements first and install them, so this layer is cached and
# re-run only when requirements.txt changes — not on every code edit.
# (Copying code before installing, or RUN pip install before COPY requirements,
# breaks the build/cache: this is the F2 failure.)
RUN pip install --no-cache-dir -r requirements.txt
COPY requirements.txt .

# Now copy the application code.
COPY app ./app

# SQLite default path is ./data/tasks.db; ensure the dir exists so a standalone
# `docker run` (SQLite mode, no Compose/Postgres) can start cleanly.
RUN mkdir -p /app/data

EXPOSE 8000

# Bind to 0.0.0.0 (not 127.0.0.1) so the API is reachable from outside the
# container; -p maps the host port to this one.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
