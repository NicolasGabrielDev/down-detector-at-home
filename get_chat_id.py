import os
import requests
from dotenv import load_dotenv


def get_required_env(name: str) -> str:
    value = os.getenv(name)

    if not value:
        raise ValueError(f"Missing required environment variable: {name}")

    return value


def get_telegram_updates(bot_token: str) -> dict:
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
    print(url)
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    return response.json()


def extract_chat_ids(updates: dict) -> list[dict]:
    chat_ids = []

    for update in updates.get("result", []):
        message = update.get("message") or update.get("edited_message")

        if not message:
            continue

        chat = message.get("chat")

        if not chat:
            continue

        chat_ids.append({
            "chat_id": chat.get("id"),
            "type": chat.get("type"),
            "title": chat.get("title"),
            "username": chat.get("username"),
            "first_name": chat.get("first_name"),
            "last_name": chat.get("last_name"),
            "text": message.get("text"),
        })

    return chat_ids


def print_chat_ids(chat_ids: list[dict]) -> None:
    if not chat_ids:
        print("No chat IDs found.")
        print("Send a message to your bot on Telegram and run this script again.")
        return

    seen = set()

    for chat in chat_ids:
        chat_id = chat["chat_id"]

        if chat_id in seen:
            continue

        seen.add(chat_id)

        print("----------------------------------------")
        print(f"Chat ID: {chat_id}")
        print(f"Type: {chat.get('type')}")
        print(f"Title: {chat.get('title')}")
        print(f"Username: {chat.get('username')}")
        print(f"First name: {chat.get('first_name')}")
        print(f"Last name: {chat.get('last_name')}")
        print(f"Last message: {chat.get('text')}")


def main() -> None:
    load_dotenv()

    bot_token = get_required_env("TELEGRAM_BOT_TOKEN")
    updates = get_telegram_updates(bot_token)
    print(updates)
    chat_ids = extract_chat_ids(updates)

    print_chat_ids(chat_ids)


if __name__ == "__main__":
    main()