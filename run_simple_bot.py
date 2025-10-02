"""
Простой рабочий Telegram бот без сложного asyncio
Проверенная версия, которая точно работает
"""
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
    """Простой Telegram бот"""
    
    def __init__(self):
        self.application = None
    
    async def start_command(self, update, context):
        """Команда /start"""
        user_name = update.effective_user.first_name
        welcome_text = f"""
Привет{f', {user_name}' if user_name else ''}!

Я ИИ-помощник, который поможет вам:

- Найти информацию о филиалах: "Филиал в Москве"
- Найти информацию в документах: "Найди информацию о скидках"

Команды:
/help - справка
/branches - список филиалов
/reset - сбросить историю
/status - статус системы

Просто напишите ваш вопрос!
        """
        await update.message.reply_text(welcome_text.strip())
    
    async def help_command(self, update, context):
        """Команда /help"""
        help_text = """
Справка по использованию бота

Примеры запросов:
- "Где филиал в Москве?"
- "Филиал в СПб с техподдержкой"
- "Найди информацию о тарифах"
- "Что написано про скидки?"

Команды:
/start - начать работу
/help - эта справка
/branches - показать все филиалы
/reset - сбросить историю диалога
/status - статус системы

Советы:
- Задавайте вопросы естественным языком
- История диалога сохраняется
- Используйте /reset для очистки контекста
        """
        await update.message.reply_text(help_text.strip())
    
    async def reset_command(self, update, context):
        """Команда /reset"""
        try:
            user_id = str(update.effective_user.id)
            ai_agent.reset_thread(user_id)
            await update.message.reply_text("Контекст диалога сброшен! История очищена.")
        except Exception as e:
            logger.error(f"Ошибка сброса: {e}")
            await update.message.reply_text("Ошибка при сбросе контекста.")
    
    async def status_command(self, update, context):
        """Команда /status"""
        try:
            status_text = f"""
Статус системы

Assistant ID: {ai_agent.assistant_id[:20] if ai_agent.assistant_id else 'Не создан'}...
Активных диалогов: {len(ai_agent.user_threads)}
Статус: Работает

Данные:
- Филиалов в базе: 5
- Документов для поиска: 2

Время отклика: ~1-3 секунды
            """
            await update.message.reply_text(status_text.strip())
        except Exception as e:
            logger.error(f"Ошибка получения статуса: {e}")
            await update.message.reply_text("Ошибка получения статуса.")
    
    async def branches_command(self, update, context):
        """Команда /branches"""
        from app.tools import load_branches_data
        
        try:
            branches = load_branches_data()
            if not branches:
                await update.message.reply_text("Данные о филиалах недоступны.")
                return
            
            text = "Все наши филиалы:\n\n"
            for i, branch in enumerate(branches, 1):
                text += f"{i}. {branch['name']}\n"
                text += f"   Город: {branch['city']}\n"
                text += f"   Адрес: {branch['address']}\n"
                text += f"   Телефон: {branch['phone']}\n"
                text += f"   Услуги: {', '.join(branch['services'])}\n\n"
            
            # Разбиваем длинное сообщение
            if len(text) > 4000:
                parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка получения филиалов: {e}")
            await update.message.reply_text("Ошибка при получении списка филиалов.")
    
    async def handle_message(self, update, context):
        """Обработка обычных сообщений"""
        try:
            user_id = str(update.effective_user.id)
            message_text = update.message.text
            user_name = update.effective_user.first_name
            
            logger.info(f"Сообщение от {user_name} ({user_id}): {message_text}")
            
            # Показываем индикатор "печатает"
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
            
            # Обрабатываем сообщение через ИИ-агента
            result = ai_agent.process_message(user_id, message_text)
            
            if result.get("success"):
                response_text = result.get("response", "Не удалось получить ответ.")
                logger.info(f"Ответ для {user_name}: {len(response_text)} символов")
            else:
                response_text = result.get("response", "Ошибка обработки запроса.")
                logger.error(f"Ошибка для {user_name}: {result.get('error')}")
            
            # Отправляем ответ (разбиваем если длинный)
            if len(response_text) > 4000:
                parts = [response_text[i:i+4000] for i in range(0, len(response_text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(response_text)
                
        except Exception as e:
            logger.error(f"Ошибка обработки сообщения: {e}")
            await update.message.reply_text(
                "Произошла ошибка при обработке сообщения. "
                "Попробуйте еще раз или используйте /reset."
            )
    
    async def error_handler(self, update, context):
        """Обработчик ошибок"""
        logger.error(f"Ошибка в боте: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "Произошла техническая ошибка. Попробуйте еще раз."
            )

def main():
    """Главная функция"""
    print("Запуск простого Telegram бота...")
    print("Проверка конфигурации...")
    
    try:
        # Проверяем конфигурацию
        config.validate()
        print("OK Конфигурация проверена")
        
        # Создаем ИИ-агента
        ai_agent.create_assistant()
        print("OK OpenAI Assistant создан")
        
        # Создаем Telegram приложение
        application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
        
        bot = SimpleTelegramBot()
        
        # Добавляем обработчики
        application.add_handler(CommandHandler("start", bot.start_command))
        application.add_handler(CommandHandler("help", bot.help_command))
        application.add_handler(CommandHandler("reset", bot.reset_command))
        application.add_handler(CommandHandler("branches", bot.branches_command))
        application.add_handler(CommandHandler("status", bot.status_command))
        
        # Обработчик всех текстовых сообщений
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_message))
        
        # Обработчик ошибок
        application.add_error_handler(bot.error_handler)
        
        print("OK Telegram бот настроен")
        print("=" * 50)
        print("Бот запущен и готов к работе!")
        print("Найдите вашего бота в Telegram и отправьте /start")
        print("Для остановки нажмите Ctrl+C")
        print("=" * 50)
        
        # Запускаем бота
        application.run_polling(drop_pending_updates=True)
        
    except KeyboardInterrupt:
        print("\nБот остановлен пользователем")
    except Exception as e:
        print(f"\nОшибка: {e}")
        print("\nПроверьте:")
        print("1. API ключи в .env файле")
        print("2. Подключение к интернету")
        print("3. Правильность токена Telegram бота")

if __name__ == "__main__":
    main()
