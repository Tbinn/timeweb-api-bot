# Dockerfile
FROM python:3.12-slim

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Создаём не-root пользователя для безопасности
RUN useradd --create-home --shell /bin/bash appuser

WORKDIR /app

# Копируем и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Копируем код бота
COPY bot.py .

# Меняем владельца файлов
RUN chown -R appuser:appuser /app

# Переключаемся на не-root пользователя
USER appuser

# Запуск бота
CMD ["python", "bot.py"]