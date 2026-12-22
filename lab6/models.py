
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from flask_sqlalchemy import SQLAlchemy


# Инициализация SQLAlchemy
db = SQLAlchemy()


# Модель для хранения истории чата
class ChatHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_message = db.Column(db.Text, nullable=False)
    llm_reply = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())


# Сервис для взаимодействия с локальной LLM через Ollama
class LLMService:
    def __init__(self, prompt_file):
        # Загружаем системный промпт из файла
        with open(prompt_file, encoding="utf-8") as file:
            self.sys_prompt = file.read()

        self.model = "qwen2.5:3b"
        self.api_url = "http://localhost:11434/api/chat"

    def chat(self, message):
        try:
            # Формируем запрос к Ollama
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": self.sys_prompt
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "stream": False
            }

            request = Request(
                self.api_url,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            # Отправляем запрос и получаем ответ
            with urlopen(request, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))

            return result["message"]["content"].strip()

        except HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            return f"Ошибка Ollama HTTP {error.code}: {details}"

        except URLError as error:
            return (
                "Не удалось подключиться к Ollama. "
                "Проверь, запущен ли Ollama. "
                f"Подробности: {error.reason}"
            )

        except Exception as error:
            return f"Ошибка при обращении к LLM: {error}"


# Создаём сервис с системным промптом
llm_1 = LLMService("prompts/prompt_1.txt")


def chat_with_llm(user_message):
    return llm_1.chat(user_message)
