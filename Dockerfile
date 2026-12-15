FROM python:3.11-slim-bookworm

WORKDIR /app

# Install minimal system dependencies + tectonic for 1-page PDF compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates libfontconfig1 libfreetype6 libgraphite2-3 libharfbuzz0b libicu72 libssl3 \
    && curl -fsSL https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.15.0/tectonic-0.15.0-x86_64-unknown-linux-musl.tar.gz \
       | tar -xz -C /usr/local/bin \
    && chmod +x /usr/local/bin/tectonic \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p data/pdfs /tmp/tectonic_cache && chmod -R 777 data /tmp/tectonic_cache

ENV XDG_CACHE_HOME=/tmp/tectonic_cache

EXPOSE 7860

CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
