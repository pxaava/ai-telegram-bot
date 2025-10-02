"""
Простой асинхронный Telegram бот на asyncio
Только бот без веб-сервера для максимальной простоты
"""
import asyncio
import logging
import sys
import os

# Добавляем корневую директорию в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from telegram.ext import Application, MessageHandler, CommandHandler, filters
from app.config import config
from app.agent import ai_agent

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SimpleTelegramBot:
    """Простой асинхронный Telegram бот"""
    
    def __init__(self):
        self.application = None
    
    async def initialize(self):
        """Инициализация бота и ИИ-агента"""
        try:
            # Проверяем конфигурацию
            config.validate()
            logger.info("✅ Конфигурация проверена")
            
            # Создаем ИИ-агента
            ai_agent.create_assistant()
            logger.info("🤖 OpenAI Assistant создан")
            
            # Создаем Telegram приложение
            self.application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
            
            # Добавляем обработчики
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            self.application.add_handler(CommandHandler("reset", self.reset_command))
            self.application.add_handler(CommandHandler("branches", self.branches_command))
            self.application.add_handler(CommandHandler("status", self.status_command))
            
            # Обработчик всех текстовых сообщений
            self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
            
            # Обработчик ошибок
            self.application.add_error_handler(self.error_handler)
            
            logger.info("📱 Telegram бот инициализирован")
            
        except Exception as e:
            logger.error(f"❌ Ошибка инициализации: {e}")
            raise
    
    async def start_command(self, update, context):
        """Команда /start"""
        user_name = update.effective_user.first_name
        welcome_text = f"""
Асинхронный ИИ-помощник запущен!

Привет{f', {user_name}' if user_name else ''}! 

Работаю на asyncio для максимальной скорости
Использую OpenAI Assistant API

Что умею:
- Поиск филиалов: "Филиал в Москве"
- Поиск в документах: "Найди информацию о скидках"

Команды:
/help - подробная справка
/branches - список всех филиалов
/reset - сбросить историю диалога
/status - статус системы

Просто напишите ваш вопрос!
        """
        await update.message.reply_text(welcome_text.strip())
    
    async def help_command(self, update, context):
        """Команда /help"""
        help_text = """
📋 Подробная справка

🏢 Примеры поиска филиалов:
• "Где филиал в Москве?"
• "Филиал в СПб с техподдержкой"
• "Консультации в Казани"
• "Офис в Екатеринбурге"

📄 Примеры поиска в документах:
• "Найди информацию о тарифах"
• "Что написано про скидки?"
• "Поиск по слову договор"
• "Информация об услугах"

⚡ Особенности asyncio версии:
• Быстрая обработка запросов
• Неблокирующие операции
• Эффективное использование ресурсов

💡 Советы:
• Задавайте вопросы естественным языком
• История диалога сохраняется
• Используйте /reset для очистки контекста
        """
        await update.message.reply_text(help_text.strip())
    
    async def reset_command(self, update, context):
        """Команда /reset"""
        try:
            user_id = str(update.effective_user.id)
            ai_agent.reset_thread(user_id)
            await update.message.reply_text("🔄 Контекст диалога сброшен! История очищена.")
        except Exception as e:
            logger.error(f"Ошибка сброса: {e}")
            await update.message.reply_text("❌ Ошибка при сбросе контекста.")
    
    async def status_command(self, update, context):
        """Команда /status"""
        try:
            status_text = f"""
📊 Статус системы

🤖 Assistant ID: {ai_agent.assistant_id[:20]}...
👥 Активных диалогов: {len(ai_agent.user_threads)}
⚡ Режим: asyncio
🔄 Статус: Работает

💾 Данные:
• Филиалов в базе: 5
• Документов для поиска: 2

🕐 Время отклика: ~1-3 секунды
            """
            await update.message.reply_text(status_text.strip())
        except Exception as e:
            logger.error(f"Ошибка получения статуса: {e}")
            await update.message.reply_text("❌ Ошибка получения статуса.")
    
    async def branches_command(self, update, context):
        """Команда /branches"""
        from app.tools import load_branches_data
        
        try:
            branches = load_branches_data()
            if not branches:
                await update.message.reply_text("❌ Данные о филиалах недоступны.")
                return
            
            text = "🏢 Все наши филиалы:\n\n"
            for i, branch in enumerate(branches, 1):
                text += f"{i}. 📍 {branch['name']}\n"
                text += f"   🏙️ {branch['city']}\n"
                text += f"   📍 {branch['address']}\n"
                text += f"   📞 {branch['phone']}\n"
                text += f"   ⚙️ {', '.join(branch['services'])}\n\n"
            
            # Разбиваем длинное сообщение
            if len(text) > 4000:
                parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка получения филиалов: {e}")
            await update.message.reply_text("❌ Ошибка при получении списка филиалов.")
    
    async def handle_message(self, update, context):
        """Обработка обычных сообщений"""
        try:
            user_id = str(update.effective_user.id)
            message_text = update.message.text
            user_name = update.effective_user.first_name
            
            logger.info(f"⚡ Сообщение от {user_name} ({user_id}): {message_text}")
            
            # Показываем индикатор "печатает"
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
            
            # Обрабатываем сообщение асинхронно
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                ai_agent.process_message, 
                user_id, 
                message_text
            )
            
            if result.get("success"):
                response_text = result.get("response", "❌ Не удалось получить ответ.")
                logger.info(f"✅ Ответ для {user_name}: {len(response_text)} символов")
            else:
                response_text = result.get("response", "❌ Ошибка обработки запроса.")
                logger.error(f"❌ Ошибка для {user_name}: {result.get('error')}")
            
            # Отправляем ответ (разбиваем если длинный)
            if len(response_text) > 4000:
                parts = [response_text[i:i+4000] for i in range(0, len(response_text), 4000)]
                for i, part in enumerate(parts):
                    if i > 0:
                        await asyncio.sleep(0.5)  # Небольшая задержка между частями
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(response_text)
                
        except Exception as e:
            logger.error(f"❌ Ошибка обработки сообщения: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при обработке сообщения. "
                "Попробуйте еще раз или используйте /reset."
            )
    
    async def error_handler(self, update, context):
        """Обработчик ошибок"""
        logger.error(f"❌ Ошибка в боте: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ Произошла техническая ошибка. Попробуйте еще раз."
            )
    
    async def run(self):
        """Запуск бота"""
        try:
            await self.initialize()
            
            logger.info("🚀 Запуск асинхронного Telegram бота...")
            
            # Запускаем polling
            await self.application.run_polling(
                poll_interval=1.0,
                timeout=10,
                bootstrap_retries=5,
                drop_pending_updates=True  # Игнорируем старые сообщения при запуске
            )
            
        except Exception as e:
            logger.error(f"❌ Ошибка запуска бота: {e}")
            raise

async def main():
    """Главная асинхронная функция"""
    print("Запуск асинхронного Telegram бота")
    print("Использует asyncio для максимальной производительности")
    print("Режим: polling (опрос Telegram каждую секунду)")
    print("Настройки: проверьте .env файл")
    print("Остановка: Ctrl+C")
    print("=" * 50)
    
    bot = SimpleTelegramBot()
    
    try:
        await bot.run()
    except KeyboardInterrupt:
        logger.info("Получен сигнал остановки")
        print("\nБот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        print(f"\nКритическая ошибка: {e}")
        print("\nПроверьте:")
        print("1. API ключи в .env файле")
        print("2. Подключение к интернету")
        print("3. Правильность токена Telegram бота")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nДо свидания!")
    except Exception as e:
        print(f"\nНеожиданная ошибка: {e}")
