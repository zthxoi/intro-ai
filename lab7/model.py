
import logging
from pathlib import Path

import requests


logger = logging.getLogger(__name__)


class OllamaService:
    """Сервис для взаимодействия с локальной моделью через Ollama."""

    def __init__(
        self,
        prompt_file,
        base_url="http://localhost:11434",
        model="qwen2.5:3b"
    ):
        # Загружаем системный промпт
        with open(prompt_file, encoding="utf-8") as file:
            self.sys_prompt = file.read()

        self.base_url = base_url
        self.model = model

    def chat(self, message, history):
        """Отправляет сообщение и историю диалога в Ollama."""

        messages = (
            [{"role": "system", "content": self.sys_prompt}]
            + history[-4:]
            + [{"role": "user", "content": message}]
        )

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 256
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=180
            )

            response.raise_for_status()
            data = response.json()

            return data["message"]["content"].strip()

        except requests.exceptions.ConnectionError:
            logger.error("Не удалось подключиться к Ollama")
            return "Ошибка: Ollama не запущена. Проверь локальный сервер."

        except requests.exceptions.Timeout:
            logger.error("Превышено время ожидания ответа Ollama")
            return "Ошибка: модель слишком долго отвечает."

        except Exception as error:
            logger.exception("Ошибка при обращении к Ollama")
            return f"Ошибка Ollama: {error}"


# Путь к системному промпту
BASE_DIR = Path(__file__).resolve().parent
PROMPT_PATH = BASE_DIR / "prompts" / "prompt_1.txt"

# Создаём сервис с моделью Qwen 2.5 3B
llm_1 = OllamaService(str(PROMPT_PATH))


def chat_with_llm(user_message, history):
    """Отправляет запрос модели и обновляет историю диалога."""

    llm_response = llm_1.chat(user_message, history)

    history.append({
        "role": "user",
        "content": user_message
    })

    history.append({
        "role": "assistant",
        "content": llm_response
    })

    return llm_response
