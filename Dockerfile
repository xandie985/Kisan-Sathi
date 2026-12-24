FROM python:3.11-slim

# Settings for the public demo: separate data for each visitor, and the two cores of a free server.
ENV PYTHONUNBUFFERED=1 HOST=0.0.0.0 PORT=7860 MODEL_DIR=/app/model DB_PATH=/tmp/kisan.db \
    TZ=Asia/Kolkata PUBLIC_DEMO=1 N_THREADS=2 ALLOWED_HOSTS=localhost,127.0.0.1,*.hf.space
WORKDIR /app

# llama.cpp and whisper.cpp wheels need the OpenMP runtime. tzdata makes "today" the date in India.
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 tzdata \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu

# Weights are fetched and checksum-verified at build time, so the container runs offline.
COPY kisan_sathi/__init__.py kisan_sathi/config.py kisan_sathi/download.py kisan_sathi/
RUN python -m kisan_sathi.download

COPY . .
RUN useradd --create-home --uid 1000 app
USER app
EXPOSE 7860
CMD ["python", "app.py"]
