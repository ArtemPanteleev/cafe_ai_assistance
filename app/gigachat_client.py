import os
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
from langchain_gigachat.chat_models import GigaChat
from langchain_core.messages import SystemMessage, HumanMessage
from app.models import OrderData

load_dotenv()

GIGACHAT_AUTH_URL = os.getenv("GIGACHAT_AUTH_URL")
GIGACHAT_SCOPE = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_CORP")
GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")
GIGACHAT_MODEL = os.getenv("GIGACHAT_MODEL", "GigaChat-2-Max")
MAX_RETRIES = 2


def get_giga_llm():
    """
    Создает и возвращает экземпляр GigaChat LLM через LangChain.
    """
    return GigaChat(
        auth_url=GIGACHAT_AUTH_URL,
        scope=GIGACHAT_SCOPE,
        credentials=GIGACHAT_CREDENTIALS,
        verify_ssl_certs=False,
        model=GIGACHAT_MODEL,
        timeout=1000,
        temperature=0.11,
        profanity_check=False,
    )


def parse_transcription(transcription: str) -> OrderData:
    """
    Парсит транскрипцию заказа с помощью GigaChat.
    Делает до 2 попыток в случае неудачи.
    Если дата/время не указаны, устанавливает текущее время + 30 минут.
    """
    system_prompt = """Ты ассистент, который помогает структурировать заказы.
Извлеки информацию из транскрипции и верни ТОЛЬКО JSON объект (без дополнительного текста).

Формат ответа (строго JSON):
{
  "type": "order",
  "customer": {
    "name": "Имя Фамилия",
    "phone": "+7-XXX-XXX-XX-XX"
  },
  "event_date": "YYYY-MM-DDTHH:MM:SS",
  "address": "Адрес доставки",
  "items": ["товар1", "товар2"]
}

Обязательные поля: name, phone, address, items.
Если дата/время доставки НЕ указаны в транскрипции, верни null для event_date.
Если какого-то другого обязательного поля нет, верни null для него."""

    user_prompt = f'Транскрипция: "{transcription}"'

    llm = get_giga_llm()

    for attempt in range(MAX_RETRIES):
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]

            response = llm.invoke(messages)
            result_text = response.content.strip()

            if result_text.startswith("```"):
                lines = result_text.split("\n")
                result_text = "\n".join(lines[1:-1])

            result_text = result_text.strip()

            order_dict = json.loads(result_text)
            print('order_dict', order_dict)

            if not order_dict.get("event_date"):
                default_time = datetime.now() + timedelta(minutes=30)
                order_dict["event_date"] = default_time.isoformat()

            if not all([
                order_dict.get("customer", {}).get("name"),
                order_dict.get("customer", {}).get("phone"),
                order_dict.get("address"),
                order_dict.get("items")
            ]):
                if attempt < MAX_RETRIES - 1:
                    continue
                raise ValueError("Не все обязательные поля заполнены")

            order_data = OrderData(**order_dict)
            return order_data

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            if attempt < MAX_RETRIES - 1:
                continue
            raise ValueError(f"Ошибка парсинга транскрипции после {MAX_RETRIES} попыток: {str(e)}")

    raise ValueError("Не удалось распарсить транскрипцию")
