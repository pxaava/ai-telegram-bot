# ИИ-агент с интеграцией в Telegram

Этот проект представляет собой ИИ-агента на базе OpenAI Assistant API, интегрированного с Telegram ботом через FastAPI сервер. Агент может искать информацию о филиалах компании и выполнять поиск в документах.

## 🚀 Возможности

- **🏢 Поиск филиалов**: Поиск информации о филиалах по городу и услугам
- **📄 Поиск в документах**: Поиск информации в загруженных текстовых файлах
- **💬 Telegram интеграция**: Полноценный бот с командами и естественным общением
- **🔧 FastAPI сервер**: RESTful API для тестирования и интеграции
- **🤖 OpenAI Assistant**: Использование современного Assistant API

## 📋 Требования

- Python 3.8+
- OpenAI API ключ
- Telegram Bot Token

## 🛠️ Установка

### 1. Клонирование и настройка окружения

```bash
# Создание виртуального окружения
python -m venv venv

# Активация (Windows)
venv\Scripts\activate

# Активация (Linux/Mac)
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Скопируйте `.env` файл и заполните необходимые значения:

```env
# OpenAI API Key (обязательно)
OPENAI_API_KEY=your_openai_api_key_here

# Telegram Bot Token (обязательно)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Webhook settings (для продакшена)
WEBHOOK_URL=https://your-domain.com/webhook
WEBHOOK_SECRET_TOKEN=your_secret_token_here

# Application settings
DEBUG=True
LOG_LEVEL=INFO
```

### 3. Получение API ключей

#### OpenAI API Key:
1. Зайдите на [platform.openai.com](https://platform.openai.com)
2. Создайте аккаунт или войдите
3. Перейдите в раздел "API Keys"
4. Создайте новый ключ

#### Telegram Bot Token:
1. Найдите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте полученный токен

## 🚀 Запуск

### Четыре способа запуска:

#### 1. 🔥 Простой asyncio бот (рекомендуется):
```bash
python run_telegram_asyncio.py
```
*Самый быстрый и простой способ. Только Telegram бот на asyncio.*

#### 2. ⚡ Полный asyncio (бот + API):
```bash
python run_asyncio.py
```
*Telegram бот + FastAPI сервер в одном процессе на asyncio.*

#### 3. 📱 Обычный polling бот:
```bash
python run_bot_polling.py
```
*Классический подход без asyncio.*

#### 4. 🌐 FastAPI сервер с webhook:
```bash
python run.py
```
*Для продакшена с публичным сервером.*

**Рекомендуется начать с первого способа (asyncio) для максимальной производительности.**

### Настройка webhook для Telegram:

Для локальной разработки используйте ngrok:

```bash
# Установите ngrok и запустите
ngrok http 8000

# Установите webhook (замените URL на ваш ngrok URL)
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://your-ngrok-url.ngrok.io/webhook"}'
```

## 📖 Использование

### Telegram команды:

- `/start` - Начать работу с ботом
- `/help` - Получить справку
- `/reset` - Сбросить контекст диалога
- `/branches` - Показать все филиалы

### Примеры запросов:

**Поиск филиалов:**
- "Филиал в Москве"
- "Где находится офис в СПб?"
- "Филиал в Казани с консультациями"
- "Техподдержка в Екатеринбурге"

**Поиск в документах:**
- "Найди информацию о тарифах"
- "Что написано про скидки?"
- "Поиск по слову 'договор'"

### API эндпоинты:

- `GET /` - Главная страница
- `GET /health` - Проверка состояния
- `POST /webhook` - Webhook для Telegram
- `POST /chat` - Прямой API для тестирования
- `POST /reset_chat/{user_id}` - Сброс контекста
- `GET /assistant/info` - Информация об ассистенте

### Тестирование через API:

```bash
# Тест чата
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"user_id": "test", "message": "Филиал в Москве"}'

# Проверка состояния
curl http://localhost:8000/health
```

## 📁 Структура проекта

```
ai-telegram-bot/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI сервер
│   ├── agent.py             # OpenAI Assistant
│   ├── tools.py             # Функции поиска
│   ├── telegram_bot.py      # Telegram бот
│   ├── config.py            # Конфигурация
│   └── data/
│       ├── branches.json    # Данные филиалов
│       └── documents/       # Документы для поиска
├── .env                     # Переменные окружения
├── requirements.txt         # Зависимости
├── run.py                   # Скрипт запуска
├── README.md
└── PLAN.md                  # Подробный план разработки
```

## 🔧 Настройка данных

### Филиалы:

Отредактируйте `app/data/branches.json` для добавления ваших филиалов:

```json
{
  "branches": [
    {
      "id": 1,
      "name": "Филиал Москва Центр",
      "city": "Москва",
      "address": "ул. Тверская, д. 1",
      "phone": "+7 (495) 123-45-67",
      "email": "moscow@company.ru",
      "working_hours": "Пн-Пт: 9:00-18:00",
      "services": ["консультации", "техподдержка"]
    }
  ]
}
```

### Документы:

Поместите текстовые файлы в папку `app/data/documents/` для поиска по ним.

## 🚀 Развертывание в продакшене

### Docker (рекомендуется):

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "run.py"]
```

### Переменные окружения для продакшена:

```env
DEBUG=False
LOG_LEVEL=WARNING
WEBHOOK_URL=https://your-domain.com/webhook
WEBHOOK_SECRET_TOKEN=your_secure_secret_token
```

## 🔍 Отладка

### Логи:

Логи выводятся в консоль. Уровень логирования настраивается через `LOG_LEVEL` в `.env`.

### Проверка состояния:

```bash
# Проверка API
curl http://localhost:8000/health

# Проверка ассистента
curl http://localhost:8000/assistant/info
```

### Типичные проблемы:

1. **Ошибка OpenAI API**: Проверьте правильность API ключа
2. **Telegram не отвечает**: Проверьте токен бота и настройку webhook
3. **Ошибки импорта**: Убедитесь, что все зависимости установлены

## 📝 Логирование

Приложение ведет подробные логи всех операций:

- Запросы к OpenAI API
- Сообщения от Telegram
- Ошибки и исключения
- Статистика использования

## 🔐 Безопасность

- Используйте `WEBHOOK_SECRET_TOKEN` для защиты webhook
- Не храните API ключи в коде
- Ограничьте доступ к серверу через firewall
- Регулярно обновляйте зависимости

## 🤝 Вклад в проект

1. Форкните репозиторий
2. Создайте ветку для новой функции
3. Внесите изменения
4. Создайте Pull Request

## 📄 Лицензия

MIT License

## 🚀 Развертывание в продакшене

Для постоянной работы бота разверните его на сервере или в облаке:

### Быстрое развертывание с Docker:

```bash
# Linux/Mac
./deploy.sh production

# Windows PowerShell
.\deploy.ps1 production
```

### Популярные платформы:

- **VPS/VDS сервер** - самый надежный вариант
- **Railway** - простое развертывание из GitHub
- **Heroku** - классическая PaaS платформа
- **DigitalOcean App Platform** - современное решение
- **Google Cloud Run** - pay-per-use модель

📖 **Подробные инструкции**: см. [DEPLOYMENT.md](DEPLOYMENT.md)

## 🆘 Поддержка

Если у вас возникли проблемы:

1. Проверьте логи приложения
2. Убедитесь в правильности настроек в `.env`
3. Проверьте доступность OpenAI API
4. Для развертывания см. [DEPLOYMENT.md](DEPLOYMENT.md)
5. Создайте Issue в репозитории

---

**Автор**: AI Development Team  
**Версия**: 1.1.0  
**Дата**: 2025
