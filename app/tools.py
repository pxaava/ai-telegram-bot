"""
Инструменты (функции) для OpenAI Assistant
"""
import json
import os
from typing import List, Dict, Any, Optional
from app.config import config

def load_branches_data() -> List[Dict[str, Any]]:
    """Загружает данные о филиалах из JSON файла"""
    try:
        with open(config.BRANCHES_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('branches', [])
    except FileNotFoundError:
        print(f"Файл {config.BRANCHES_FILE} не найден")
        return []
    except json.JSONDecodeError:
        print(f"Ошибка чтения JSON файла {config.BRANCHES_FILE}")
        return []

def find_branch(city: str, service: Optional[str] = None) -> Dict[str, Any]:
    """
    Поиск филиала по городу и опционально по услуге
    
    Args:
        city: Название города для поиска
        service: Опциональная услуга для фильтрации
    
    Returns:
        Словарь с результатами поиска
    """
    branches = load_branches_data()
    
    if not branches:
        return {
            "success": False,
            "message": "Данные о филиалах недоступны",
            "branches": []
        }
    
    # Поиск по городу (нечувствительный к регистру)
    city_lower = city.lower().strip()
    found_branches = []
    
    for branch in branches:
        branch_city = branch.get('city', '').lower()
        if city_lower in branch_city or branch_city in city_lower:
            # Если указана услуга, проверяем её наличие
            if service:
                service_lower = service.lower().strip()
                branch_services = [s.lower() for s in branch.get('services', [])]
                if any(service_lower in bs or bs in service_lower for bs in branch_services):
                    found_branches.append(branch)
            else:
                found_branches.append(branch)
    
    if found_branches:
        return {
            "success": True,
            "message": f"Найдено филиалов: {len(found_branches)}",
            "branches": found_branches
        }
    else:
        # Предложим альтернативы
        available_cities = list(set(branch.get('city', '') for branch in branches))
        return {
            "success": False,
            "message": f"Филиал в городе '{city}' не найден",
            "available_cities": available_cities,
            "branches": []
        }

def search_in_documents(query: str, file_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Поиск информации в документах
    
    Args:
        query: Поисковый запрос
        file_path: Опциональный путь к конкретному файлу
    
    Returns:
        Результаты поиска
    """
    documents_dir = config.DOCUMENTS_DIR
    
    if not os.path.exists(documents_dir):
        return {
            "success": False,
            "message": "Папка с документами не найдена",
            "results": []
        }
    
    results = []
    query_lower = query.lower().strip()
    
    try:
        # Если указан конкретный файл
        if file_path and os.path.exists(file_path):
            files_to_search = [file_path]
        else:
            # Ищем во всех текстовых файлах
            files_to_search = []
            for root, dirs, files in os.walk(documents_dir):
                for file in files:
                    if file.endswith(('.txt', '.md', '.json', '.csv')):
                        files_to_search.append(os.path.join(root, file))
        
        for file_path in files_to_search:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                    
                    # Поиск по строкам
                    for line_num, line in enumerate(lines, 1):
                        if query_lower in line.lower():
                            results.append({
                                "file": os.path.basename(file_path),
                                "line_number": line_num,
                                "content": line.strip(),
                                "file_path": file_path
                            })
            except Exception as e:
                print(f"Ошибка чтения файла {file_path}: {e}")
                continue
        
        if results:
            return {
                "success": True,
                "message": f"Найдено совпадений: {len(results)}",
                "query": query,
                "results": results
            }
        else:
            return {
                "success": False,
                "message": f"По запросу '{query}' ничего не найдено",
                "query": query,
                "results": []
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"Ошибка поиска: {str(e)}",
            "results": []
        }

# Определение схем функций для OpenAI Assistant
FUNCTION_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "find_branch",
            "description": "Поиск филиала компании по городу и опционально по услуге",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Название города для поиска филиала"
                    },
                    "service": {
                        "type": "string",
                        "description": "Опциональная услуга для фильтрации (например: консультации, техподдержка, оформление документов)"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_documents",
            "description": "Поиск информации в загруженных документах",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Поисковый запрос для поиска в документах"
                    },
                    "file_path": {
                        "type": "string",
                        "description": "Опциональный путь к конкретному файлу для поиска"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

# Маппинг имен функций к их реализации
FUNCTION_MAPPING = {
    "find_branch": find_branch,
    "search_in_documents": search_in_documents
}
