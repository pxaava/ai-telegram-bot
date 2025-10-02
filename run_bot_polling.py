"""
Запуск Telegram бота с polling (опросом) для локального тестирования
Этот скрипт не требует webhook и публичного сервера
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

class TelegramBotPolling:
    """Telegram бот с polling для локального тестирования"""
    
    def __init__(self):
        self.application = None
    
    async def start_command(self, update, context):
        """Обработка команды /start"""
        user_name = update.effective_user.first_name
        welcome_text = f"""
Добро пожаловать в ИИ-помощник!

Привет{f', {user_name}' if user_name else ''}! Я помогу вам:

🏢 Найти информацию о филиалах - просто спросите "Где филиал в Москве?" или "Филиал в СПб с техподдержкой"

📄 Найти информацию в документах - загрузите документы или спросите о содержимом

Доступные команды:
/help - справка по использованию
/reset - сбросить контекст диалога
/branches - показать все филиалы

Просто напишите свой вопрос, и я постараюсь помочь!
        """
        await update.message.reply_text(welcome_text.strip())
    
    async def help_command(self, update, context):
        """Обработка команды /help"""
        help_text = """
📋 Справка по использованию бота

Что я умею:

🏢 Поиск филиалов:
• "Филиал в Москве"
• "Где находится офис в СПб?"
• "Филиал в Казани с консультациями"
• "Техподдержка в Екатеринбурге"

📄 Поиск в документах:
• "Найди информацию о тарифах"
• "Что написано про скидки?"
• "Поиск по слову 'договор'"

Команды:
/start - начать работу
/help - эта справка
/reset - сбросить историю диалога
/branches - показать все филиалы

Советы:
• Задавайте вопросы естественным языком
• Для поиска филиалов указывайте город
• Можете уточнять нужную услугу
• История диалога сохраняется между сообщениями

Если что-то не работает, используйте /reset для сброса контекста.
        """
        await update.message.reply_text(help_text.strip())
    
    async def reset_command(self, update, context):
        """Обработка команды /reset"""
        try:
            user_id = str(update.effective_user.id)
            ai_agent.reset_thread(user_id)
            reset_text = """
🔄 Контекст диалога сброшен

История нашего разговора очищена. Теперь можете начать новый диалог с чистого листа!

Чем могу помочь?
            """
            await update.message.reply_text(reset_text.strip())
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
                text += f"📞 {branch['phone']}\n"
                text += f"📧 {branch['email']}\n"
                text += f"🕒 {branch['working_hours']}\n"
                text += f"⚙️ Услуги: {', '.join(branch['services'])}\n\n"
            
            # Telegram имеет ограничение на длину сообщения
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
            
            logger.info(f"Получено сообщение от {user_name} ({user_id}): {message_text}")
            
            # Отправляем индикатор "печатает"
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
            
            # Обрабатываем сообщение через ИИ-агента
            result = ai_agent.process_message(user_id, message_text)
            
            if result.get("success"):
                response_text = result.get("response", "Извините, не удалось получить ответ.")
            else:
                response_text = result.get("response", "Произошла ошибка при обработке запроса.")
                logger.error(f"Ошибка обработки сообщения: {result.get('error')}")
            
            # Отправляем ответ пользователю
            if len(response_text) > 4000:
                parts = [response_text[i:i+4000] for i in range(0, len(response_text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(response_text)
            
        except Exception as e:
            logger.error(f"Ошибка обработки сообщения: {e}")
            await update.message.reply_text(
                "Извините, произошла ошибка при обработке вашего сообщения. Попробуйте еще раз или используйте /reset."
            )
    
    async def error_handler(self, update, context):
        """Обработка ошибок"""
        logger.error(f"Ошибка в боте: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "Произошла ошибка. Попробуйте еще раз или используйте /reset."
            )
    
    async def initialize(self):
        """Инициализация бота"""
        try:
            # Проверяем конфигурацию
            config.validate()
            logger.info("Конфигурация проверена успешно")
            
            # Создаем ассистента
            ai_agent.create_assistant()
            logger.info("OpenAI Assistant создан")
            
            # Создаем приложение Telegram
            self.application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
            
            # Добавляем обработчики команд
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            self.application.add_handler(CommandHandler("reset", self.reset_command))
            self.application.add_handler(CommandHandler("branches", self.branches_command))
            
            # Добавляем обработчик сообщений
            self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
            
            # Добавляем обработчик ошибок
            self.application.add_error_handler(self.error_handler)
            
            logger.info("Telegram бот инициализирован")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации бота: {e}")
            raise
    
    async def run(self):
        """Запуск бота"""
        try:
            await self.initialize()
            
            logger.info("Запуск Telegram бота с polling...")
            logger.info("Для остановки нажмите Ctrl+C")
            
            # Запускаем бота с polling
            await self.application.run_polling(
                poll_interval=1.0,
                timeout=10,
                bootstrap_retries=5,
                read_timeout=10,
                write_timeout=10,
                connect_timeout=10,
                pool_timeout=10,
            )
            
        except Exception as e:
            logger.error(f"Ошибка запуска бота: {e}")
            raise

async def main():
    """Главная функция"""
    print("🤖 Запуск Telegram бота с polling...")
    print("📋 Проверьте настройки в файле .env перед запуском!")
    print("🔄 Бот будет опрашивать Telegram каждую секунду")
    print("⏹️  Для остановки нажмите Ctrl+C")
    print("-" * 50)
    
    bot = TelegramBotPolling()
    
    try:
        await bot.run()
    except KeyboardInterrupt:
        logger.info("Получен сигнал остановки")
        print("\n🛑 Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        print(f"\n❌ Критическая ошибка: {e}")
        print("\nПроверьте:")
        print("1. Правильность токена в .env файле")
        print("2. Наличие API ключа OpenAI")
        print("3. Подключение к интернету")

if __name__ == "__main__":
    asyncio.run(main())
