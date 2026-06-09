# Dockerfile untuk Hugging Face Spaces (SDK: Docker)
# Menjalankan aplikasi FastAPI PulmoScan di port 7860 (default HF Spaces)

FROM python:3.12-slim

# Dependency sistem yang dibutuhkan TensorFlow saat runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# HF Spaces menjalankan kontainer sebagai user non-root (uid 1000)
RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

WORKDIR /app

# Install dependency Python lebih dulu (memanfaatkan cache build)
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Salin seluruh kode aplikasi (termasuk folder models/ dan static/)
COPY --chown=user . .

# HF Spaces mengharapkan aplikasi berjalan di port 7860
EXPOSE 7860

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
