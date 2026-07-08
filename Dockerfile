FROM python:3.12-slim

# Устанавливаем клиент postgres для работы pg_isready
RUN apt-get update && apt-get install -y postgresql-client && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всё содержимое текущей папки в /app в контейнере
COPY . .

# Даем права на запуск entrypoint.sh
RUN chmod +x entrypoint.sh

EXPOSE 8000

# Healthcheck для приложения
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# скрипт сработает каждый раз при запуске контейнера app
  ENTRYPOINT ["./entrypoint.sh"]
# Запуск веб-сервера (Задание 1)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]