
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python train_model.py

ENV FLASK_ENV=production

EXPOSE 5000

CMD ["sh", "-c", "gunicorn --preload -w 1 --timeout 120 -b 0.0.0.0:${PORT:-5000} wsgi:app"]
