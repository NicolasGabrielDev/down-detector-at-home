import os
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from urllib.parse import urlparse

import requests

from dotenv import load_dotenv

@dataclass
class UrlState:
    last_ok_notification_at: float = 0
    was_down: bool = False


@dataclass
class AppConfig:
    telegram_bot_token: str
    telegram_chat_id: str
    check_interval_seconds: int
    ok_notification_interval_seconds: int
    request_timeout_seconds: int
    urls_file: str


def load_config() -> AppConfig:
    load_dotenv()

    return AppConfig(
        telegram_bot_token=get_required_env("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=get_required_env("TELEGRAM_CHAT_ID"),
        check_interval_seconds=get_int_env("CHECK_INTERVAL_SECONDS", 60),
        ok_notification_interval_seconds=get_int_env("OK_NOTIFICATION_INTERVAL_SECONDS", 3600),
        request_timeout_seconds=get_int_env("REQUEST_TIMEOUT_SECONDS", 10),
        urls_file=os.getenv("URLS_FILE", "urls.txt"),
    )


def get_required_env(name: str) -> str:
    value = os.getenv(name)

    if not value:
        raise ValueError(f"Missing required environment variable: {name}")

    return value


def get_int_env(name: str, default: int) -> int:
    value = os.getenv(name)

    if not value:
        return default

    try:
        return int(value)
    except ValueError:
        raise ValueError(f"Environment variable {name} must be an integer")


def load_urls(file_path: str) -> list[str]:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"URL file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file.readlines()
            if line.strip()
        ]


def is_valid_url(url: str) -> bool:
    parsed_url = urlparse(url)

    return parsed_url.scheme in ["http", "https"] and bool(parsed_url.netloc)


def check_url(url: str, timeout_seconds: int) -> tuple[bool, Optional[int], Optional[str]]:
    try:
        response = requests.get(url, timeout=timeout_seconds)

        if response.status_code == 200 or response.reason.upper() == "OK":
            return True, response.status_code, None

        return False, response.status_code, f"Unexpected status: {response.status_code} {response.reason}"

    except requests.RequestException as exception:
        return False, None, str(exception)


def send_telegram_message(bot_token: str, chat_id: str, message: str) -> None:
    telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    response = requests.post(
        telegram_url,
        data={
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML",
        },
        timeout=10,
    )

    response.raise_for_status()


def format_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def build_invalid_url_message(url: str) -> str:
    return (
        "Down Detector at Home\n\n"
        f"Invalid URL format\n"
        f"URL: {url}\n"
        f"Time: {format_timestamp()}"
    )


def build_down_message(url: str, status_code: Optional[int], error: Optional[str]) -> str:
    status_text = status_code if status_code is not None else "No status"

    return (
        "Down Detector at Home\n\n"
        f"Service may be DOWN\n"
        f"URL: {url}\n"
        f"Status: {status_text}\n"
        f"Error: {error or 'Request failed'}\n"
        f"Time: {format_timestamp()}"
    )


def build_ok_message(url: str, status_code: Optional[int]) -> str:
    return (
        "Down Detector at Home\n\n"
        f"Service is OK\n"
        f"URL: {url}\n"
        f"Status: {status_code}\n"
        f"Time: {format_timestamp()}"
    )


def build_recovery_message(url: str, status_code: Optional[int]) -> str:
    return (
        "Down Detector at Home\n\n"
        f"Service recovered\n"
        f"URL: {url}\n"
        f"Status: {status_code}\n"
        f"Time: {format_timestamp()}"
    )


def should_send_ok_notification(state: UrlState, interval_seconds: int) -> bool:
    now = time.time()

    return now - state.last_ok_notification_at >= interval_seconds


def update_ok_notification_time(state: UrlState) -> None:
    state.last_ok_notification_at = time.time()


def monitor_urls(config: AppConfig) -> None:
    urls = load_urls(config.urls_file)
    states = {url: UrlState() for url in urls}

    while True:
        for url in urls:
            state = states[url]

            if not is_valid_url(url):
                message = build_invalid_url_message(url)
                send_telegram_message(config.telegram_bot_token, config.telegram_chat_id, message)
                continue

            is_ok, status_code, error = check_url(url, config.request_timeout_seconds)

            if is_ok:
                if state.was_down:
                    message = build_recovery_message(url, status_code)
                    send_telegram_message(config.telegram_bot_token, config.telegram_chat_id, message)
                    state.was_down = False
                    update_ok_notification_time(state)
                    continue

                if should_send_ok_notification(state, config.ok_notification_interval_seconds):
                    message = build_ok_message(url, status_code)
                    send_telegram_message(config.telegram_bot_token, config.telegram_chat_id, message)
                    update_ok_notification_time(state)

                continue

            message = build_down_message(url, status_code, error)
            send_telegram_message(config.telegram_bot_token, config.telegram_chat_id, message)
            state.was_down = True

        time.sleep(config.check_interval_seconds)


def main() -> None:
    config = load_config()
    monitor_urls(config)


if __name__ == "__main__":
    main()