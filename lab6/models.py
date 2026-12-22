
import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from flask_sqlalchemy import SQLAlchemy


# Настройка путей и переменных окружения
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")
YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")

if not YANDEX_API_KEY or not YANDEX_FOLDER_ID:
    raise RuntimeError(
        "Не найдены YANDEX_API_KEY или YANDEX_FOLDER_ID в файле .env"
    )


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Инициализация SQLAlchemy
db = SQLAlchemy()


# Модель для хранения истории чата
class ChatHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_message = db.Column(db.Text, nullable=False)
    llm_reply = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())


# Сервис взаимодействия с YandexGPT
class LLMService:
    def __init__(self, prompt_file):
        # Загружаем системный промпт
        with open(prompt_file, encoding="utf-8") as file:
            self.sys_prompt = file.read()

        # Создаём клиента Yandex AI Studio
        self.client = OpenAI(
            api_key=YANDEX_API_KEY,
            base_url="https://ai.api.cloud.yandex.net/v1",
            project=YANDEX_FOLDER_ID
        )

        self.model = f"gpt://{YANDEX_FOLDER_ID}/yandexgpt-5.1"

    def chat(self, message):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": self.sys_prompt
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                temperature=0.3,
                max_tokens=1024
            )

            return response.choices[0].message.content.strip()

        except Exception as error:
            logger.exception("Ошибка при обращении к YandexGPT")
            return f"Ошибка YandexGPT: {error}"


# Создаём сервис с системным промптом
llm_1 = LLMService(str(BASE_DIR / "prompts" / "prompt_1.txt"))


def chat_with_llm(user_message):
    return llm_1.chat(user_message)
