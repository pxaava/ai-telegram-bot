# 🚀 Развертывание Telegram бота в продакшене

Это руководство поможет вам развернуть Telegram бота на различных платформах для постоянной работы.

## 📋 Подготовка к развертыванию

### 1. Настройка переменных окружения

Скопируйте `.env.example` в `.env` и заполните:

```bash
cp .env.example .env
```

Обязательные переменные:
- `OPENAI_API_KEY` - ключ OpenAI API
- `TELEGRAM_BOT_TOKEN` - токен Telegram бота

### 2. Проверка локально

Перед развертыванием убедитесь, что бот работает локально:

```bash
python run_simple_bot.py
```

## 🐳 Развертывание с Docker

### Вариант 1: Docker Compose (рекомендуется)

```bash
# Сборка и запуск
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

### Вариант 2: Docker напрямую

```bash
# Сборка образа
docker build -t ai-telegram-bot .

# Запуск контейнера
docker run -d \
  --name ai-telegram-bot \
  --restart unless-stopped \
  -e OPENAI_API_KEY="your_key" \
  -e TELEGRAM_BOT_TOKEN="your_token" \
  ai-telegram-bot
```

## ☁️ Развертывание в облаке

### 1. VPS/VDS сервер

#### Подготовка сервера (Ubuntu/Debian):

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Установка Docker Compose
sudo apt install docker-compose -y

# Добавление пользователя в группу docker
sudo usermod -aG docker $USER
```

#### Развертывание:

```bash
# Клонирование проекта
git clone <your-repo-url>
cd ai-telegram-bot

# Настройка переменных окружения
cp .env.example .env
nano .env  # Заполните ключи

# Запуск
docker-compose up -d
```

### 2. Railway

1. Зарегистрируйтесь на [Railway](https://railway.app)
2. Подключите GitHub репозиторий
3. Добавьте переменные окружения:
   - `OPENAI_API_KEY`
   - `TELEGRAM_BOT_TOKEN`
4. Railway автоматически развернет проект

### 3. Heroku

```bash
# Установка Heroku CLI
# Логин
heroku login

# Создание приложения
heroku create your-bot-name

# Настройка переменных
heroku config:set OPENAI_API_KEY="your_key"
heroku config:set TELEGRAM_BOT_TOKEN="your_token"

# Развертывание
git push heroku main
```

### 4. DigitalOcean App Platform

1. Создайте аккаунт на [DigitalOcean](https://digitalocean.com)
2. Перейдите в App Platform
3. Подключите GitHub репозиторий
4. Настройте переменные окружения
5. Выберите план и разверните

### 5. Google Cloud Run

```bash
# Аутентификация
gcloud auth login

# Настройка проекта
gcloud config set project YOUR_PROJECT_ID

# Сборка и развертывание
gcloud run deploy ai-telegram-bot \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY="your_key",TELEGRAM_BOT_TOKEN="your_token"
```

### 6. AWS ECS/Fargate

1. Создайте ECR репозиторий
2. Соберите и загрузите образ
3. Создайте ECS кластер
4. Настройте Task Definition
5. Запустите сервис

## 🔧 Настройка для продакшена

### Переменные окружения для продакшена:

```env
DEBUG=False
LOG_LEVEL=WARNING
```

### Мониторинг и логирование:

```bash
# Просмотр логов Docker
docker logs -f ai-telegram-bot

# Просмотр логов Docker Compose
docker-compose logs -f telegram-bot
```

## 🔄 Обновление бота

### С Docker Compose:

```bash
# Остановка
docker-compose down

# Обновление кода (git pull или загрузка новых файлов)
git pull

# Пересборка и запуск
docker-compose up -d --build
```

### С Docker:

```bash
# Остановка и удаление контейнера
docker stop ai-telegram-bot
docker rm ai-telegram-bot

# Пересборка образа
docker build -t ai-telegram-bot .

# Запуск нового контейнера
docker run -d --name ai-telegram-bot --restart unless-stopped \
  -e OPENAI_API_KEY="your_key" \
  -e TELEGRAM_BOT_TOKEN="your_token" \
  ai-telegram-bot
```

## 🛡️ Безопасность

1. **Никогда не коммитьте .env файл в Git**
2. **Используйте сильные секретные токены**
3. **Регулярно обновляйте зависимости**
4. **Настройте файрвол на сервере**
5. **Используйте HTTPS для webhook (если применимо)**

## 📊 Мониторинг

### Проверка статуса:

```bash
# Docker
docker ps
docker logs ai-telegram-bot

# Docker Compose
docker-compose ps
docker-compose logs telegram-bot
```

### Автоматический перезапуск:

Все примеры включают `--restart unless-stopped`, что обеспечивает автоматический перезапуск при сбоях.

## 🆘 Устранение неполадок

### Частые проблемы:

1. **Бот не отвечает**: Проверьте токен и API ключи
2. **Ошибки OpenAI**: Проверьте лимиты и баланс аккаунта
3. **Проблемы с Docker**: Проверьте логи контейнера
4. **Нехватка памяти**: Увеличьте ресурсы сервера

### Полезные команды:

```bash
# Проверка ресурсов
docker stats

# Вход в контейнер для отладки
docker exec -it ai-telegram-bot bash

# Перезапуск сервиса
docker-compose restart telegram-bot
```

## 💰 Стоимость

### Примерные затраты в месяц:

- **VPS (1GB RAM)**: $5-10
- **Railway**: $5-20 (в зависимости от использования)
- **Heroku**: $7-25
- **DigitalOcean**: $5-12
- **Google Cloud Run**: $0-10 (pay-per-use)

### Дополнительные расходы:

- **OpenAI API**: зависит от использования
- **Домен** (если нужен): $10-15/год

---

**Рекомендация**: Для начала используйте VPS с Docker Compose - это самый надежный и экономичный вариант.
