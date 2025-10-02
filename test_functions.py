"""
Скрипт для тестирования функций поиска без OpenAI API
"""
import sys
import os
import json

# Добавляем корневую директорию в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.tools import find_branch, search_in_documents

def test_branch_search():
    """Тестирование поиска филиалов"""
    print("Тестирование поиска филиалов:")
    print("-" * 40)
    
    # Тест 1: Поиск по городу
    result = find_branch("Москва")
    print(f"Поиск 'Москва': {result['success']}")
    if result['success']:
        for branch in result['branches']:
            print(f"  - {branch['name']}: {branch['address']}")
    
    print()
    
    # Тест 2: Поиск с услугой
    result = find_branch("Санкт-Петербург", "техподдержка")
    print(f"Поиск 'СПб + техподдержка': {result['success']}")
    if result['success']:
        for branch in result['branches']:
            print(f"  - {branch['name']}: {', '.join(branch['services'])}")
    
    print()
    
    # Тест 3: Несуществующий город
    result = find_branch("Владивосток")
    print(f"Поиск 'Владивосток': {result['success']}")
    if not result['success']:
        print(f"  Сообщение: {result['message']}")
        print(f"  Доступные города: {result.get('available_cities', [])}")

def test_document_search():
    """Тестирование поиска в документах"""
    print("\nТестирование поиска в документах:")
    print("-" * 40)
    
    # Тест 1: Поиск по слову "скидки"
    result = search_in_documents("скидки")
    print(f"Поиск 'скидки': {result['success']}")
    if result['success']:
        for item in result['results'][:3]:  # Показываем первые 3 результата
            print(f"  - {item['file']}:{item['line_number']}: {item['content'][:50]}...")
    
    print()
    
    # Тест 2: Поиск по слову "тарифы"
    result = search_in_documents("тарифы")
    print(f"Поиск 'тарифы': {result['success']}")
    if result['success']:
        print(f"  Найдено совпадений: {len(result['results'])}")
    
    print()
    
    # Тест 3: Поиск несуществующего слова
    result = search_in_documents("несуществующее_слово")
    print(f"Поиск 'несуществующее_слово': {result['success']}")
    if not result['success']:
        print(f"  Сообщение: {result['message']}")

def test_config():
    """Тестирование конфигурации"""
    print("\nТестирование конфигурации:")
    print("-" * 40)
    
    try:
        from app.config import config
        print(f"Базовая директория: {config.BASE_DIR}")
        print(f"Директория данных: {config.DATA_DIR}")
        print(f"Файл филиалов: {os.path.exists(config.BRANCHES_FILE)}")
        print(f"Директория документов: {os.path.exists(config.DOCUMENTS_DIR)}")
        
        # Проверяем наличие API ключей (не показываем их)
        print(f"OpenAI API Key: {'OK' if config.OPENAI_API_KEY and config.OPENAI_API_KEY != 'your_openai_api_key_here' else 'НЕ НАСТРОЕН'}")
        print(f"Telegram Token: {'OK' if config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_BOT_TOKEN != 'your_telegram_bot_token_here' else 'НЕ НАСТРОЕН'}")
        
    except Exception as e:
        print(f"Ошибка конфигурации: {e}")

def main():
    """Главная функция тестирования"""
    print("Тестирование функций ИИ-агента")
    print("=" * 50)
    
    test_config()
    test_branch_search()
    test_document_search()
    
    print("\nТестирование завершено!")
    print("\nДля полного тестирования:")
    print("1. Заполните API ключи в .env файле")
    print("2. Запустите сервер: python run.py")
    print("3. Протестируйте API: curl http://localhost:8000/health")

if __name__ == "__main__":
    main()
