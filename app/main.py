"""
FastAPI сервер для ИИ-агента с интеграцией Telegram
"""
import logging
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.config import config
from app.agent import ai_agent
from app.telegram_bot import telegram_bot, process_telegram_update

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    # Startup
    logger.info("Запуск приложения...")
    
    try:
        # Проверяем конфигурацию
        config.validate()
        logger.info("Конфигурация проверена успешно")
        
        # Создаем ассистента
        ai_agent.create_assistant()
        logger.info("OpenAI Assistant создан")
        
        # Инициализируем Telegram бота
        await telegram_bot.initialize()
        logger.info("Telegram бот инициализирован")
        
        logger.info("Приложение успешно запущено!")
        
    except Exception as e:
        logger.error(f"Ошибка при запуске приложения: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Завершение работы приложения...")
    await telegram_bot.shutdown()
    logger.info("Приложение завершено")

# Создание FastAPI приложения
app = FastAPI(
    title="AI Telegram Bot",
    description="ИИ-агент для поиска филиалов и документов с интеграцией в Telegram",
    version="1.0.0",
    lifespan=lifespan
)

def verify_webhook_token(request: Request):
    """Проверка токена webhook для безопасности (отключено для локальной разработки)"""
    # Для локальной разработки проверка токена отключена
    pass

@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {"message": "AI Telegram Bot is running!", "status": "ok"}

@app.get("/health")
async def health_check():
    """Проверка состояния сервера"""
    return {
        "status": "healthy",
        "assistant_id": ai_agent.assistant_id,
        "active_threads": len(ai_agent.user_threads)
    }

@app.post("/webhook")
async def webhook(request: Request, _: None = Depends(verify_webhook_token)):
    """
    Webhook для получения обновлений от Telegram
    """
    try:
        # Получаем данные от Telegram
        update_data = await request.json()
        logger.info(f"Получено обновление от Telegram: {update_data}")
        
        # Обрабатываем обновление
        await process_telegram_update(update_data)
        
        return {"status": "ok"}
        
    except Exception as e:
        logger.error(f"Ошибка обработки webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/chat")
async def chat_api(request: Request):
    """
    Прямой API для тестирования чата (без Telegram)
    """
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

@app.post("/reset_chat/{user_id}")
async def reset_chat(user_id: str):
    """
    Сброс контекста чата для пользователя
    """
    try:
        new_thread_id = ai_agent.reset_thread(user_id)
        return {
            "message": f"Контекст чата сброшен для пользователя {user_id}",
            "new_thread_id": new_thread_id
        }
    except Exception as e:
        logger.error(f"Ошибка сброса чата: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/assistant/info")
async def assistant_info():
    """
    Информация об ассистенте
    """
    return {
        "assistant_id": ai_agent.assistant_id,
        "active_threads": len(ai_agent.user_threads),
        "user_threads": list(ai_agent.user_threads.keys())
    }

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Глобальный обработчик исключений"""
    logger.error(f"Необработанная ошибка: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=config.DEBUG
    )
