FROM python:3.9-slim

RUN apt-get update \
    && apt-get install -y gcc python3-dev musl-dev libpq-dev netcat-traditional \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY entrypoint.sh .
RUN chmod +x entrypoint.sh
CMD ["./entrypoint.sh"]