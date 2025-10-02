"""
Telegram бот для интеграции с ИИ-агентом
"""
import logging
from typing import Dict, Any
from telegram import Bot, Update
from telegram.constants import ParseMode
from app.config import config
from app.agent import ai_agent

logger = logging.getLogger(__name__)

class TelegramBot:
    """Класс для работы с Telegram ботом"""
    
    def __init__(self):
        self.bot = None
        self.bot_info = None
    
    async def initialize(self):
        """Инициализация бота"""
        try:
            self.bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
            self.bot_info = await self.bot.get_me()
            logger.info(f"Бот инициализирован: @{self.bot_info.username}")
            
            # Устанавливаем команды бота
            await self.set_bot_commands()
            
        except Exception as e:
            logger.error(f"Ошибка инициализации бота: {e}")
            raise
    
    async def set_bot_commands(self):
        """Устанавливает команды бота"""
        try:
            from telegram import BotCommand
            
            commands = [
                BotCommand("start", "Начать работу с ботом"),
                BotCommand("help", "Получить справку"),
                BotCommand("reset", "Сбросить контекст диалога"),
                BotCommand("branches", "Показать все филиалы"),
            ]
            
            await self.bot.set_my_commands(commands)
            logger.info("Команды бота установлены")
            
        except Exception as e:
            logger.error(f"Ошибка установки команд: {e}")
    
    async def send_message(self, chat_id: int, text: str, parse_mode: str = ParseMode.MARKDOWN):
        """
        Отправка сообщения пользователю
        
        Args:
            chat_id: ID чата
            text: Текст сообщения
            parse_mode: Режим парсинга (Markdown или HTML)
        """
        try:
            # Telegram имеет ограничение на длину сообщения (4096 символов)
            if len(text) > 4000:
                # Разбиваем длинное сообщение на части
                parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
                for part in parts:
                    await self.bot.send_message(
                        chat_id=chat_id,
                        text=part,
                        parse_mode=parse_mode
                    )
            else:
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=text,
                    parse_mode=parse_mode
                )
                
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения: {e}")
            # Пробуем отправить без форматирования
            try:
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=text
                )
            except Exception as e2:
                logger.error(f"Критическая ошибка отправки сообщения: {e2}")
    
    async def handle_start_command(self, chat_id: int, user_name: str = None):
        """Обработка команды /start"""
        welcome_text = f"""
🤖 *Добро пожаловать в ИИ-помощник!*

Привет{f', {user_name}' if user_name else ''}! Я помогу вам:

🏢 *Найти информацию о филиалах* - просто спросите "Где филиал в Москве?" или "Филиал в СПб с техподдержкой"

📄 *Найти информацию в документах* - загрузите документы или спросите о содержимом

*Доступные команды:*
/help - справка по использованию
/reset - сбросить контекст диалога
/branches - показать все филиалы

Просто напишите свой вопрос, и я постараюсь помочь! 😊
        """
        await self.send_message(chat_id, welcome_text.strip())
    
    async def handle_help_command(self, chat_id: int):
        """Обработка команды /help"""
        help_text = """
📋 *Справка по использованию бота*

*Что я умею:*

🏢 *Поиск филиалов:*
• "Филиал в Москве"
• "Где находится офис в СПб?"
• "Филиал в Казани с консультациями"
• "Техподдержка в Екатеринбурге"

📄 *Поиск в документах:*
• "Найди информацию о тарифах"
• "Что написано про скидки?"
• "Поиск по слову 'договор'"

*Команды:*
/start - начать работу
/help - эта справка
/reset - сбросить историю диалога
/branches - показать все филиалы

*Советы:*
• Задавайте вопросы естественным языком
• Для поиска филиалов указывайте город
• Можете уточнять нужную услугу
• История диалога сохраняется между сообщениями

Если что-то не работает, используйте /reset для сброса контекста.
        """
        await self.send_message(chat_id, help_text.strip())
    
    async def handle_reset_command(self, chat_id: int, user_id: str):
        """Обработка команды /reset"""
        try:
            ai_agent.reset_thread(user_id)
            reset_text = """
🔄 *Контекст диалога сброшен*

История нашего разговора очищена. Теперь можете начать новый диалог с чистого листа!

Чем могу помочь?
            """
            await self.send_message(chat_id, reset_text.strip())
        except Exception as e:
            logger.error(f"Ошибка сброса контекста: {e}")
            await self.send_message(chat_id, "Произошла ошибка при сбросе контекста.")
    
    async def handle_branches_command(self, chat_id: int):
        """Обработка команды /branches"""
        from app.tools import load_branches_data
        
        try:
            branches = load_branches_data()
            if not branches:
                await self.send_message(chat_id, "Данные о филиалах недоступны.")
                return
            
            text = "🏢 *Наши филиалы:*\n\n"
            
            for branch in branches:
                text += f"📍 *{branch['name']}*\n"
                text += f"🏙️ {branch['city']}\n"
                text += f"📍 {branch['address']}\n"
                text += f"📞 {branch['phone']}\n"
                text += f"📧 {branch['email']}\n"
                text += f"🕒 {branch['working_hours']}\n"
                text += f"⚙️ Услуги: {', '.join(branch['services'])}\n\n"
            
            await self.send_message(chat_id, text)
            
        except Exception as e:
            logger.error(f"Ошибка получения списка филиалов: {e}")
            await self.send_message(chat_id, "Произошла ошибка при получении списка филиалов.")
    
    async def handle_message(self, chat_id: int, user_id: str, message_text: str, user_name: str = None):
        """
        Обработка обычного сообщения пользователя
        
        Args:
            chat_id: ID чата
            user_id: ID пользователя
            message_text: Текст сообщения
            user_name: Имя пользователя
        """
        try:
            # Отправляем индикатор "печатает"
            await self.bot.send_chat_action(chat_id=chat_id, action="typing")
            
            # Обрабатываем сообщение через ИИ-агента
            result = ai_agent.process_message(str(user_id), message_text)
            
            if result.get("success"):
                response_text = result.get("response", "Извините, не удалось получить ответ.")
            else:
                response_text = result.get("response", "Произошла ошибка при обработке запроса.")
                logger.error(f"Ошибка обработки сообщения: {result.get('error')}")
            
            # Отправляем ответ пользователю
            await self.send_message(chat_id, response_text)
            
        except Exception as e:
            logger.error(f"Ошибка обработки сообщения: {e}")
            await self.send_message(
                chat_id, 
                "Извините, произошла ошибка при обработке вашего сообщения. Попробуйте еще раз или используйте /reset."
            )
    
    async def shutdown(self):
        """Завершение работы бота"""
        logger.info("Завершение работы Telegram бота")

# Глобальный экземпляр бота
telegram_bot = TelegramBot()

async def process_telegram_update(update_data: Dict[str, Any]):
    """
    Обработка обновления от Telegram
    
    Args:
        update_data: Данные обновления от Telegram
    """
    try:
        update = Update.de_json(update_data, telegram_bot.bot)
        
        if not update or not update.message:
            logger.warning("Получено обновление без сообщения")
            return
        
        message = update.message
        chat_id = message.chat_id
        user_id = message.from_user.id
        user_name = message.from_user.first_name
        
        # Обработка команд
        if message.text and message.text.startswith('/'):
            command = message.text.split()[0].lower()
            
            if command == '/start':
                await telegram_bot.handle_start_command(chat_id, user_name)
            elif command == '/help':
                await telegram_bot.handle_help_command(chat_id)
            elif command == '/reset':
                await telegram_bot.handle_reset_command(chat_id, str(user_id))
            elif command == '/branches':
                await telegram_bot.handle_branches_command(chat_id)
            else:
                await telegram_bot.send_message(
                    chat_id, 
                    "Неизвестная команда. Используйте /help для получения справки."
                )
        
        # Обработка обычных сообщений
        elif message.text:
            await telegram_bot.handle_message(chat_id, user_id, message.text, user_name)
        
        else:
            await telegram_bot.send_message(
                chat_id,
                "Пока я работаю только с текстовыми сообщениями. Напишите ваш вопрос текстом."
            )
    
    except Exception as e:
        logger.error(f"Ошибка обработки обновления Telegram: {e}")
        # Пытаемся отправить сообщение об ошибке, если возможно
        try:
            if 'chat_id' in locals():
                await telegram_bot.send_message(
                    chat_id,
                    "Произошла ошибка при обработке вашего сообщения."
                )
        except:
            pass
