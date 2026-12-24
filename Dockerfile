FROM python:3.11.18-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GUNICORN_CMD_ARGS="--no-control-socket --umask 0o077"

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg libgl1 libglib2.0-0 libpq5 libsm6 libxext6 \
    && apt-get clean && rm -r /var/lib/apt/lists/* \
    && useradd --create-home --user-group --uid 10001 cytocv

COPY deploy/linux/requirements.txt /app/
RUN python -m pip install --no-cache-dir --only-binary=:all: \
        --no-binary=opencv-rolling-ball -r requirements.txt \
    && python -m pip check

COPY ./cytocv /app/
COPY --chmod=755 start.sh start-worker.sh /app/
RUN chown cytocv:cytocv /app
USER cytocv
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", "cytocv.wsgi:application"]
