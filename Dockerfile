FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    librsvg2-bin \
    fonts-noto-cjk \
    python3-pil \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

ENV HOST=0.0.0.0
ENV PORT=8000
ENV TZ=Asia/Hong_Kong
ENV LEARNAI_DB_PATH=/data/learnai.db

RUN mkdir -p /data && python3 generate_covers.py

EXPOSE 8000
CMD ["python3", "server.py"]
