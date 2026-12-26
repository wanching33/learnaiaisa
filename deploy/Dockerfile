FROM python:3.11-slim

WORKDIR /app
COPY . /app

ENV HOST=0.0.0.0
ENV PORT=8000
ENV TZ=Asia/Hong_Kong

EXPOSE 8000
CMD ["python3", "server.py"]
