# Down Detector at Home

We have DownDetector at home.

A small Python monitor that reads URLs from a `urls.txt` file, checks whether they are responding correctly, and sends Telegram notifications through a bot.

The idea is simple: check if your sites are still alive and notify you when something goes down.

No complex dashboard. No overengineering. Just a small monitor running at home, on a VPS, or inside Docker.

## Features

- Reads URLs from `urls.txt`
- Validates whether each URL is suitable for a GET request
- Sends HTTP GET requests to each URL
- Considers the URL OK when the response is `200` or `OK`
- Sends periodic Telegram messages when the service is healthy
- Sends an immediate alert when a URL fails
- Sends a recovery notification when a URL comes back online
- Allows configuration through a `.env` file
- Can run locally with Python or inside Docker

## Project structure

```txt
down-detector-at-home/
├── README.md
├── README.pt.md
├── requirements.txt
├── script.py
├── get_chat_id.py
├── urls.example.txt
├── urls.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── .env
└── venv/
```

## Configuration

Create a `.env` file in the project root:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
CHECK_INTERVAL_SECONDS=60
OK_NOTIFICATION_INTERVAL_SECONDS=3600
REQUEST_TIMEOUT_SECONDS=10
URLS_FILE=urls.txt
```

## Environment variables

| Variable | Description |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Telegram bot token |
| `TELEGRAM_CHAT_ID` | Chat ID that will receive the messages |
| `CHECK_INTERVAL_SECONDS` | Interval between each monitoring cycle |
| `OK_NOTIFICATION_INTERVAL_SECONDS` | Interval for sending healthy status messages |
| `REQUEST_TIMEOUT_SECONDS` | Maximum waiting time for each request |
| `URLS_FILE` | File containing the list of URLs |

## Getting the Telegram chat ID

If you do not know your `TELEGRAM_CHAT_ID`, send a message to your bot first, such as:

```txt
/start
```

Then run:

```bash
python get_chat_id.py
```

The script will print the recent chat IDs found by the bot. Copy the correct value and add it to your `.env` file.

## URLs file

Inside `urls.txt`, add one URL per line:

```txt
https://example.com
https://github.com
https://google.com
```

URLs must start with `http://` or `https://`.

## Running with Docker

This is the recommended way to run the project on a VPS.

Build and start the container:

```bash
docker compose up -d --build
```

View logs:

```bash
docker compose logs -f
```

Stop viewing logs without stopping the container:

```bash
Ctrl + C
```

Stop the monitor:

```bash
docker compose down
```

Restart the monitor:

```bash
docker compose restart
```

Check if the container is running:

```bash
docker ps
```

Because the Docker Compose file uses `restart: unless-stopped`, the container will start again automatically if the VPS restarts, unless you manually stop it.

## Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY script.py .
COPY get_chat_id.py .
COPY urls.txt .

CMD ["python", "script.py"]
```

## docker-compose.yml

```yaml
services:
  down-detector-at-home:
    build: .
    container_name: down-detector-at-home
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - ./urls.txt:/app/urls.txt
```

## .dockerignore

```txt
venv
__pycache__
*.pyc
.env
.git
.gitignore
```

## Running locally with Python

Create the virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment:

```bash
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the monitor:

```bash
python script.py
```

To stop it:

```bash
Ctrl + C
```

## How it works

The script reads every URL from the configured file, validates each address, and sends a GET request.

When the response is `200` or has the reason `OK`, the service is considered healthy. In this case, a confirmation message is only sent from time to time, according to the `OK_NOTIFICATION_INTERVAL_SECONDS` value.

When the request fails, returns an unexpected status, or does not complete, an alert is immediately sent to Telegram.

When a URL that was previously down starts responding again, the script sends a recovery message.

## Message example

```txt
Down Detector at Home

Service may be DOWN
URL: https://example.com
Status: No status
Error: Connection timeout
Time: 2026-05-19 12:00:00
```

## Responsible use

This project is intended to monitor websites and services that you own or are authorized to check.

Do not use it to generate excessive traffic, stress third-party services, bypass rate limits, or perform any kind of abusive automated request behavior.

Keep reasonable intervals between checks, especially when monitoring external services.

## Note

This project does not try to replace a complete monitoring platform.

The goal is simple: check whether your sites are working and send a Telegram message when something goes down.

No complex dashboard, no excessive setup, no enterprise cosplay.
