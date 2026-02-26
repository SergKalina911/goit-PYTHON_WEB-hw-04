FROM python:3.13-slim

WORKDIR /app

COPY . /app

# Перевірка каталогу storage та файлу data.json
RUN mkdir -p /app/storage && touch /app/storage/data.json

EXPOSE 3000 5000

CMD ["python", "main.py"]
