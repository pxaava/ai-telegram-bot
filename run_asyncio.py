"""
Асинхронный запуск ИИ-агента с FastAPI + Telegram Bot через asyncio
Объединяет веб-сервер и Telegram бота в одном процессе
"""
import asyncio
import logging
import sys
import os
from contextlib import asynccontextmanager

# Добавляем корневую директорию в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from telegram.ext import Application, MessageHandler, CommandHandler, filters
from telegram import Update

from app.config import config
from app.agent import ai_agent

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AsyncAIBot:
    """Асинхронный ИИ-бот с FastAPI и Telegram"""
    
    def __init__(self):
        self.telegram_app = None
        self.fastapi_app = None
        self.server = None
    
    async def initialize_ai_agent(self):
        """Инициализация ИИ-агента"""
        try:
            config.validate()
            logger.info("Конфигурация проверена успешно")
            
            ai_agent.create_assistant()
            logger.info("OpenAI Assistant создан")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации ИИ-агента: {e}")
            raise
    
    async def initialize_telegram(self):
        """Инициализация Telegram бота"""
        try:
            self.telegram_app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
            
            # Добавляем обработчики команд
            self.telegram_app.add_handler(CommandHandler("start", self.start_command))
            self.telegram_app.add_handler(CommandHandler("help", self.help_command))
            self.telegram_app.add_handler(CommandHandler("reset", self.reset_command))
            self.telegram_app.add_handler(CommandHandler("branches", self.branches_command))
            
            # Добавляем обработчик сообщений
            self.telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
            
            # Добавляем обработчик ошибок
            self.telegram_app.add_error_handler(self.error_handler)
            
            # Инициализируем приложение
            await self.telegram_app.initialize()
            logger.info("Telegram бот инициализирован")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации Telegram бота: {e}")
            raise
    
    def create_fastapi_app(self):
        """Создание FastAPI приложения"""
        
        @asynccontextmanager
        async def lifespan(app: FastAPI):
            # Startup
            logger.info("Запуск FastAPI приложения...")
            yield
            # Shutdown
            logger.info("Завершение FastAPI приложения...")
        
        app = FastAPI(
            title="Async AI Telegram Bot",
            description="Асинхронный ИИ-агент с FastAPI и Telegram",
            version="1.0.0",
            lifespan=lifespan
        )
        
        @app.get("/")
        async def root():
            return {"message": "Async AI Telegram Bot is running!", "status": "ok"}
        
        @app.get("/health")
        async def health_check():
            return {
                "status": "healthy",
                "assistant_id": ai_agent.assistant_id,
                "active_threads": len(ai_agent.user_threads),
                "telegram_running": self.telegram_app is not None
            }
        
        @app.post("/chat")
        async def chat_api(request: Request):
            try:
                data = await request.json()
                user_id = data.get("user_id", "test_user")
                message = data.get("message", "")
                
                if not message:
                    raise HTTPException(status_code=400, detail="Message is required")
                
                # Обрабатываем сообщение через ИИ-агента
                result = ai_agent.process_message(user_id, message)
                
                return {
                    "user_id": user_id,
                    "message": message,
                    "response": result.get("response", "Ошибка обработки"),
                    "success": result.get("success", False)
                }
                
            except Exception as e:
                logger.error(f"Ошибка в chat API: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @app.post("/telegram_update")
        async def telegram_update(request: Request):
            """Эндпоинт для обработки обновлений Telegram (если нужен webhook)"""
            try:
                update_data = await request.json()
                update = Update.de_json(update_data, self.telegram_app.bot)
                await self.telegram_app.process_update(update)
                return {"status": "ok"}
            except Exception as e:
                logger.error(f"Ошибка обработки Telegram update: {e}")
                raise HTTPException(status_code=500, detail="Internal server error")
        
        @app.get("/assistant/info")
        async def assistant_info():
            return {
                "assistant_id": ai_agent.assistant_id,
                "active_threads": len(ai_agent.user_threads),
                "user_threads": list(ai_agent.user_threads.keys())
            }
        
        self.fastapi_app = app
        return app
    
    # Telegram обработчики команд
    async def start_command(self, update, context):
        """Обработка команды /start"""
        user_name = update.effective_user.first_name
        welcome_text = f"""
🤖 Добро пожаловать в асинхронный ИИ-помощник!

Привет{f', {user_name}' if user_name else ''}! Я работаю на asyncio и помогу вам:

🏢 Найти информацию о филиалах
📄 Найти информацию в документах

Команды: /help /reset /branches

Просто напишите свой вопрос!
        """
        await update.message.reply_text(welcome_text.strip())
    
    async def help_command(self, update, context):
        """Обработка команды /help"""
        help_text = """
📋 Справка по использованию асинхронного бота

🏢 Поиск филиалов:
• "Филиал в Москве"
• "Где находится офис в СПб?"
• "Техподдержка в Екатеринбурге"

📄 Поиск в документах:
• "Найди информацию о тарифах"
• "Что написано про скидки?"

⚡ Особенности:
• Работает на asyncio
• Быстрая обработка запросов
• Одновременно доступен веб-API

🌐 Веб-интерфейс: http://localhost:8000
📊 Статус: http://localhost:8000/health
        """
        await update.message.reply_text(help_text.strip())
    
    async def reset_command(self, update, context):
        """Обработка команды /reset"""
        try:
            user_id = str(update.effective_user.id)
            ai_agent.reset_thread(user_id)
            await update.message.reply_text("🔄 Контекст диалога сброшен! Можете начать заново.")
        except Exception as e:
            logger.error(f"Ошибка сброса контекста: {e}")
            await update.message.reply_text("Произошла ошибка при сбросе контекста.")
    
    async def branches_command(self, update, context):
        """Обработка команды /branches"""
        from app.tools import load_branches_data
        
        try:
            branches = load_branches_data()
            if not branches:
                await update.message.reply_text("Данные о филиалах недоступны.")
                return
            
            text = "🏢 Наши филиалы:\n\n"
            for branch in branches:
                text += f"📍 {branch['name']}\n"
                text += f"🏙️ {branch['city']}\n"
                text += f"📍 {branch['address']}\n"
                text += f"📞 {branch['phone']}\n\n"
            
            if len(text) > 4000:
                parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка получения списка филиалов: {e}")
            await update.message.reply_text("Произошла ошибка при получении списка филиалов.")
    
    async def handle_message(self, update, context):
        """Обработка обычных сообщений"""
        try:
            user_id = str(update.effective_user.id)
            message_text = update.message.text
            user_name = update.effective_user.first_name
            
            logger.info(f"[ASYNC] Получено сообщение от {user_name} ({user_id}): {message_text}")
            
            # Отправляем индикатор "печатает"
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
            
            # Обрабатываем сообщение через ИИ-агента асинхронно
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, ai_agent.process_message, user_id, message_text)
            
            if result.get("success"):
                response_text = result.get("response", "Извините, не удалось получить ответ.")
            else:
                response_text = result.get("response", "Произошла ошибка при обработке запроса.")
                logger.error(f"Ошибка обработки сообщения: {result.get('error')}")
            
            # Отправляем ответ
            if len(response_text) > 4000:
                parts = [response_text[i:i+4000] for i in range(0, len(response_text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(response_text)
                
        except Exception as e:
            logger.error(f"Ошибка обработки сообщения: {e}")
            await update.message.reply_text(
                "Извините, произошла ошибка при обработке вашего сообщения."
            )
    
    async def error_handler(self, update, context):
        """Обработка ошибок Telegram"""
        logger.error(f"Ошибка в Telegram боте: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "Произошла ошибка. Попробуйте еще раз."
            )
    
    async def start_telegram_polling(self):
        """Запуск Telegram бота с polling"""
        try:
            logger.info("Запуск Telegram polling...")
            await self.telegram_app.start()
            await self.telegram_app.updater.start_polling(
                poll_interval=1.0,
                timeout=10,
                bootstrap_retries=5,
                read_timeout=10,
                write_timeout=10,
                connect_timeout=10,
                pool_timeout=10,
            )
            logger.info("Telegram polling запущен")
        except Exception as e:
            logger.error(f"Ошибка запуска Telegram polling: {e}")
            raise
    
    async def stop_telegram_polling(self):
        """Остановка Telegram бота"""
        if self.telegram_app:
            logger.info("Остановка Telegram polling...")
            await self.telegram_app.updater.stop()
            await self.telegram_app.stop()
            await self.telegram_app.shutdown()
            logger.info("Telegram polling остановлен")
    
    async def start_fastapi_server(self):
        """Запуск FastAPI сервера"""
        try:
            config_uvicorn = uvicorn.Config(
                app=self.fastapi_app,
                host="0.0.0.0",
                port=8000,
                log_level="info",
                access_log=True
            )
            self.server = uvicorn.Server(config_uvicorn)
            
            logger.info("Запуск FastAPI сервера на http://0.0.0.0:8000")
            await self.server.serve()
            
        except Exception as e:
            logger.error(f"Ошибка запуска FastAPI сервера: {e}")
            raise
    
    async def run(self):
        """Главный метод запуска всех сервисов"""
        try:
            # Инициализация компонентов
            await self.initialize_ai_agent()
            await self.initialize_telegram()
            self.create_fastapi_app()
            
            # Запуск Telegram polling в фоне
            telegram_task = asyncio.create_task(self.start_telegram_polling())
            
            # Запуск FastAPI сервера (блокирующий)
            await self.start_fastapi_server()
            
        except KeyboardInterrupt:
            logger.info("Получен сигнал остановки")
        except Exception as e:
            logger.error(f"Критическая ошибка: {e}")
            raise
        finally:
            # Остановка сервисов
            await self.stop_telegram_polling()
            if self.server:
                self.server.should_exit = True

async def main():
    """Главная асинхронная функция"""
    print("🚀 Запуск асинхронного ИИ-агента...")
    print("⚡ Используется asyncio для максимальной производительности")
    print("🤖 Telegram бот: polling")
    print("🌐 FastAPI сервер: http://localhost:8000")
    print("📊 Статус: http://localhost:8000/health")
    print("💬 Тест API: http://localhost:8000/docs")
    print("⏹️  Для остановки нажмите Ctrl+C")
    print("-" * 60)
    
    bot = AsyncAIBot()
    
    try:
        await bot.run()
    except KeyboardInterrupt:
        print("\n🛑 Приложение остановлено пользователем")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        print("\nПроверьте:")
        print("1. Правильность API ключей в .env файле")
        print("2. Подключение к интернету")
        print("3. Доступность портов 8000")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 До свидания!")
    except Exception as e:
        print(f"\n💥 Неожиданная ошибка: {e}")
