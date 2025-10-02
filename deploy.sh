#!/bin/bash

# Скрипт быстрого развертывания Telegram бота
# Использование: ./deploy.sh [production|development]

set -e

MODE=${1:-development}
echo "🚀 Развертывание в режиме: $MODE"

# Проверка наличия .env файла
if [ ! -f .env ]; then
    echo "❌ Файл .env не найден!"
    echo "📋 Скопируйте .env.example в .env и заполните переменные:"
    echo "   cp .env.example .env"
    echo "   nano .env"
    exit 1
fi

# Проверка Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен!"
    echo "📦 Установите Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# Проверка Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose не установлен!"
    echo "📦 Установите Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Проверки пройдены"

# Остановка существующих контейнеров
echo "🛑 Остановка существующих контейнеров..."
docker-compose down 2>/dev/null || true

# Сборка образа
echo "🔨 Сборка Docker образа..."
docker-compose build

# Запуск в зависимости от режима
if [ "$MODE" = "production" ]; then
    echo "🌐 Запуск в продакшн режиме..."
    docker-compose up -d
    
    echo "✅ Бот запущен в продакшн режиме!"
    echo "📊 Просмотр логов: docker-compose logs -f"
    echo "🛑 Остановка: docker-compose down"
    
else
    echo "🔧 Запуск в режиме разработки..."
    docker-compose up
fi

echo "🎉 Развертывание завершено!"
