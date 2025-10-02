"""
Конфигурация приложения
"""
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class Config:
    """Класс конфигурации приложения"""
    
    # OpenAI настройки
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Telegram настройки
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    
    # Настройки приложения
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Пути к файлам
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, "app", "data")
    BRANCHES_FILE = os.path.join(DATA_DIR, "branches.json")
    DOCUMENTS_DIR = os.path.join(DATA_DIR, "documents")
    
    # OpenAI Assistant настройки
    ASSISTANT_NAME = "Помощник по филиалам и документам"
    ASSISTANT_INSTRUCTIONS = """
    Ты - полезный ассистент компании, который помогает клиентам находить информацию о филиалах и искать информацию в документах.
    
    Твои основные функции:
    1. Поиск информации о филиалах компании по городам
    2. Поиск информации в загруженных документах
    
    Всегда отвечай на русском языке, будь вежливым и предоставляй точную информацию.
    Если не можешь найти информацию, честно об этом скажи и предложи альтернативные варианты.
    """
    
    @classmethod
    def validate(cls):
        """Проверка обязательных настроек"""
        required_settings = [
            "OPENAI_API_KEY",
            "TELEGRAM_BOT_TOKEN"
        ]
        
        missing = []
        for setting in required_settings:
            if not getattr(cls, setting):
                missing.append(setting)
        
        if missing:
            raise ValueError(f"Отсутствуют обязательные настройки: {', '.join(missing)}")
        
        return True

# Создаем экземпляр конфигурации
config = Config()
