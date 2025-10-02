# Скрипт быстрого развертывания Telegram бота для Windows
# Использование: .\deploy.ps1 [production|development]

param(
    [string]$Mode = "development"
)

Write-Host "🚀 Развертывание в режиме: $Mode" -ForegroundColor Green

# Проверка наличия .env файла
if (-not (Test-Path ".env")) {
    Write-Host "❌ Файл .env не найден!" -ForegroundColor Red
    Write-Host "📋 Скопируйте .env.example в .env и заполните переменные:" -ForegroundColor Yellow
    Write-Host "   Copy-Item .env.example .env" -ForegroundColor Cyan
    Write-Host "   notepad .env" -ForegroundColor Cyan
    exit 1
}

# Проверка Docker
try {
    docker --version | Out-Null
} catch {
    Write-Host "❌ Docker не установлен!" -ForegroundColor Red
    Write-Host "📦 Установите Docker Desktop: https://docs.docker.com/desktop/windows/" -ForegroundColor Yellow
    exit 1
}

# Проверка Docker Compose
try {
    docker-compose --version | Out-Null
} catch {
    Write-Host "❌ Docker Compose не установлен!" -ForegroundColor Red
    Write-Host "📦 Docker Compose обычно входит в Docker Desktop" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Проверки пройдены" -ForegroundColor Green

# Остановка существующих контейнеров
Write-Host "🛑 Остановка существующих контейнеров..." -ForegroundColor Yellow
try {
    docker-compose down 2>$null
} catch {
    # Игнорируем ошибки если контейнеры не запущены
}

# Сборка образа
Write-Host "🔨 Сборка Docker образа..." -ForegroundColor Blue
docker-compose build

# Запуск в зависимости от режима
if ($Mode -eq "production") {
    Write-Host "🌐 Запуск в продакшн режиме..." -ForegroundColor Green
    docker-compose up -d
    
    Write-Host "✅ Бот запущен в продакшн режиме!" -ForegroundColor Green
    Write-Host "📊 Просмотр логов: docker-compose logs -f" -ForegroundColor Cyan
    Write-Host "🛑 Остановка: docker-compose down" -ForegroundColor Cyan
} else {
    Write-Host "🔧 Запуск в режиме разработки..." -ForegroundColor Blue
    docker-compose up
}

Write-Host "🎉 Развертывание завершено!" -ForegroundColor Green
