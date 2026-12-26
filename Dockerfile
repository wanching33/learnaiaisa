FROM python:3.11-slim

WORKDIR /app
COPY . /app

ENV HOST=0.0.0.0
ENV PORT=8000
ENV TZ=Asia/Hong_Kong
ENV LEARNAI_DB_PATH=/data/learnai.db

RUN mkdir -p /data && python3 generate_covers.py

EXPOSE 8000
CMD ["python3", "server.py"]
