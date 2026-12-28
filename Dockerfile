FROM python:3.12-slim

WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY app/ app/
COPY frontend.py .

RUN useradd -m chat && install -d -o chat /data
USER chat

ENV CHECKPOINT_DB=/data/agent_checkpoints.sqlite3
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
