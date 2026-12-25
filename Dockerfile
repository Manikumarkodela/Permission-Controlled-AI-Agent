FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
RUN useradd --create-home --uid 10001 agent && mkdir -p /app/data && chown -R agent:agent /app

USER agent
ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "-m", "app.main"]
