"""
OpenAI Assistant для работы с филиалами и документами
"""
import json
import time
from typing import Dict, Any, Optional, List
from openai import OpenAI
from app.config import config
from app.tools import FUNCTION_SCHEMAS, FUNCTION_MAPPING

class AIAgent:
    """Класс для работы с OpenAI Assistant"""
    
    def __init__(self):
        """Инициализация агента"""
        self.client = OpenAI(
            api_key=config.OPENAI_API_KEY,
            default_headers={"OpenAI-Beta": "assistants=v2"}
        )
        self.assistant_id = None
        self.user_threads = {}  # Хранение thread_id для каждого пользователя
        
    def create_assistant(self) -> str:
        """
        Создает нового ассистента или возвращает существующего
        
        Returns:
            ID ассистента
        """
        try:
            # Создаем нового ассистента с v2 API
            assistant = self.client.beta.assistants.create(
                name=config.ASSISTANT_NAME,
                instructions=config.ASSISTANT_INSTRUCTIONS,
                model="gpt-4-1106-preview",
                tools=FUNCTION_SCHEMAS
            )
            
            self.assistant_id = assistant.id
            print(f"Создан ассистент с ID: {self.assistant_id}")
            return self.assistant_id
            
        except Exception as e:
            print(f"Ошибка создания ассистента: {e}")
            raise
    
    def get_or_create_thread(self, user_id: str) -> str:
        """
        Получает существующий thread для пользователя или создает новый
        
        Args:
            user_id: ID пользователя
            
        Returns:
            ID треда
        """
        if user_id in self.user_threads:
            return self.user_threads[user_id]
        
        try:
            thread = self.client.beta.threads.create()
            self.user_threads[user_id] = thread.id
            print(f"Создан новый thread {thread.id} для пользователя {user_id}")
            return thread.id
        except Exception as e:
            print(f"Ошибка создания треда: {e}")
            raise
    
    def reset_thread(self, user_id: str) -> str:
        """
        Сбрасывает thread для пользователя (создает новый)
        
        Args:
            user_id: ID пользователя
            
        Returns:
            ID нового треда
        """
        if user_id in self.user_threads:
            del self.user_threads[user_id]
        
        return self.get_or_create_thread(user_id)
    
    def add_message_to_thread(self, thread_id: str, message: str) -> None:
        """
        Добавляет сообщение в thread
        
        Args:
            thread_id: ID треда
            message: Текст сообщения
        """
        try:
            self.client.beta.threads.messages.create(
                thread_id=thread_id,
                role="user",
                content=message
            )
        except Exception as e:
            print(f"Ошибка добавления сообщения: {e}")
            raise
    
    def run_assistant(self, thread_id: str) -> Dict[str, Any]:
        """
        Запускает ассистента для обработки сообщений в треде
        
        Args:
            thread_id: ID треда
            
        Returns:
            Результат выполнения
        """
        if not self.assistant_id:
            raise ValueError("Ассистент не создан")
        
        try:
            # Создаем run
            run = self.client.beta.threads.runs.create(
                thread_id=thread_id,
                assistant_id=self.assistant_id
            )
            
            # Ждем завершения
            return self._wait_for_run_completion(thread_id, run.id)
            
        except Exception as e:
            print(f"Ошибка запуска ассистента: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": "Извините, произошла ошибка при обработке вашего запроса."
            }
    
    def _wait_for_run_completion(self, thread_id: str, run_id: str, max_wait_time: int = 60) -> Dict[str, Any]:
        """
        Ожидает завершения run и обрабатывает требования к вызову функций
        
        Args:
            thread_id: ID треда
            run_id: ID run
            max_wait_time: Максимальное время ожидания в секундах
            
        Returns:
            Результат выполнения
        """
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            try:
                run = self.client.beta.threads.runs.retrieve(
                    thread_id=thread_id,
                    run_id=run_id
                )
                
                if run.status == "completed":
                    # Получаем последнее сообщение ассистента
                    messages = self.client.beta.threads.messages.list(thread_id=thread_id)
                    
                    if messages.data:
                        last_message = messages.data[0]
                        if last_message.role == "assistant":
                            response_text = ""
                            for content in last_message.content:
                                if content.type == "text":
                                    response_text += content.text.value
                            
                            return {
                                "success": True,
                                "response": response_text
                            }
                    
                    return {
                        "success": False,
                        "error": "Не удалось получить ответ ассистента",
                        "response": "Извините, не удалось получить ответ."
                    }
                
                elif run.status == "requires_action":
                    # Обрабатываем вызовы функций
                    tool_outputs = []
                    
                    for tool_call in run.required_action.submit_tool_outputs.tool_calls:
                        function_name = tool_call.function.name
                        function_args = json.loads(tool_call.function.arguments)
                        
                        # Вызываем соответствующую функцию
                        if function_name in FUNCTION_MAPPING:
                            try:
                                result = FUNCTION_MAPPING[function_name](**function_args)
                                tool_outputs.append({
                                    "tool_call_id": tool_call.id,
                                    "output": json.dumps(result, ensure_ascii=False)
                                })
                            except Exception as e:
                                tool_outputs.append({
                                    "tool_call_id": tool_call.id,
                                    "output": json.dumps({
                                        "success": False,
                                        "error": str(e)
                                    }, ensure_ascii=False)
                                })
                        else:
                            tool_outputs.append({
                                "tool_call_id": tool_call.id,
                                "output": json.dumps({
                                    "success": False,
                                    "error": f"Неизвестная функция: {function_name}"
                                }, ensure_ascii=False)
                            })
                    
                    # Отправляем результаты функций
                    self.client.beta.threads.runs.submit_tool_outputs(
                        thread_id=thread_id,
                        run_id=run_id,
                        tool_outputs=tool_outputs
                    )
                
                elif run.status in ["failed", "cancelled", "expired"]:
                    return {
                        "success": False,
                        "error": f"Run завершился со статусом: {run.status}",
                        "response": "Извините, произошла ошибка при обработке запроса."
                    }
                
                # Ждем немного перед следующей проверкой
                time.sleep(1)
                
            except Exception as e:
                print(f"Ошибка при ожидании завершения run: {e}")
                return {
                    "success": False,
                    "error": str(e),
                    "response": "Произошла ошибка при обработке запроса."
                }
        
        return {
            "success": False,
            "error": "Превышено время ожидания",
            "response": "Извините, обработка запроса заняла слишком много времени."
        }
    
    def process_message(self, user_id: str, message: str) -> Dict[str, Any]:
        """
        Обрабатывает сообщение пользователя
        
        Args:
            user_id: ID пользователя
            message: Текст сообщения
            
        Returns:
            Ответ ассистента
        """
        try:
            # Получаем или создаем thread для пользователя
            thread_id = self.get_or_create_thread(user_id)
            
            # Добавляем сообщение в thread
            self.add_message_to_thread(thread_id, message)
            
            # Запускаем ассистента
            result = self.run_assistant(thread_id)
            
            return result
            
        except Exception as e:
            print(f"Ошибка обработки сообщения: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": "Извините, произошла ошибка при обработке вашего сообщения."
            }

# Глобальный экземпляр агента
ai_agent = AIAgent()
