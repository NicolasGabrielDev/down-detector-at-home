# Down Detector at Home

We have DownDetector at home.

Um monitor simples em Python que lê URLs de um arquivo `urls.txt`, verifica se elas estão respondendo corretamente e envia notificações para o Telegram usando um bot.

A ideia é simples: verificar se seus sites continuam funcionando e avisar quando algo sair do ar.

Sem painel complexo. Sem engenharia exagerada. Só um monitor pequeno rodando em casa, em uma VPS ou dentro do Docker.

## Funcionalidades

- Lê URLs a partir do arquivo `urls.txt`
- Valida se a URL possui formato adequado para requisição GET
- Faz requisições HTTP GET em cada URL
- Considera a URL OK quando o retorno é `200` ou `OK`
- Envia mensagens periódicas no Telegram quando o serviço está funcionando
- Envia alerta imediatamente quando uma URL falha
- Envia aviso de recuperação quando uma URL volta a funcionar
- Permite configurar intervalos e credenciais via `.env`
- Pode rodar localmente com Python ou dentro do Docker

## Estrutura do projeto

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

## Configuração

Crie um arquivo `.env` na raiz do projeto:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
CHECK_INTERVAL_SECONDS=60
OK_NOTIFICATION_INTERVAL_SECONDS=3600
REQUEST_TIMEOUT_SECONDS=10
URLS_FILE=urls.txt
```

## Variáveis de ambiente

| Variável | Descrição |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Token do bot do Telegram |
| `TELEGRAM_CHAT_ID` | ID do chat que receberá as mensagens |
| `CHECK_INTERVAL_SECONDS` | Intervalo entre cada ciclo de verificação |
| `OK_NOTIFICATION_INTERVAL_SECONDS` | Intervalo para enviar mensagens quando está tudo OK |
| `REQUEST_TIMEOUT_SECONDS` | Tempo máximo de espera para cada requisição |
| `URLS_FILE` | Arquivo com a lista de URLs |

## Obtendo o chat ID do Telegram

Se você ainda não sabe o valor do `TELEGRAM_CHAT_ID`, envie uma mensagem para o seu bot primeiro, por exemplo:

```txt
/start
```

Depois execute:

```bash
python get_chat_id.py
```

O script vai listar os chats recentes encontrados pelo bot. Copie o valor correto e coloque no arquivo `.env`.

## Arquivo de URLs

No arquivo `urls.txt`, coloque uma URL por linha:

```txt
https://example.com
https://github.com
https://google.com
```

As URLs precisam começar com `http://` ou `https://`.

## Rodando com Docker

Esta é a forma recomendada para rodar o projeto em uma VPS.

Monte a imagem e inicie o container:

```bash
docker compose up -d --build
```

Veja os logs:

```bash
docker compose logs -f
```

Para sair dos logs sem parar o container:

```bash
Ctrl + C
```

Para parar o monitor:

```bash
docker compose down
```

Para reiniciar o monitor:

```bash
docker compose restart
```

Para verificar se o container está rodando:

```bash
docker ps
```

Como o Docker Compose usa `restart: unless-stopped`, o container volta automaticamente se a VPS reiniciar, desde que você não tenha parado manualmente.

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

## Rodando localmente com Python

Crie o ambiente virtual:

```bash
python -m venv venv
```

Ative o ambiente virtual:

```bash
source venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute o monitor:

```bash
python script.py
```

Para parar:

```bash
Ctrl + C
```

## Como funciona

O script lê todas as URLs do arquivo configurado, valida cada endereço e faz uma requisição GET.

Quando a resposta é `200` ou possui razão `OK`, o serviço é considerado funcionando. Nesses casos, uma mensagem de confirmação é enviada apenas de tempos em tempos, conforme o valor de `OK_NOTIFICATION_INTERVAL_SECONDS`.

Quando a requisição falha, retorna um status inesperado ou não completa, o alerta é enviado imediatamente para o Telegram.

Quando uma URL que estava fora volta a responder, o script envia uma mensagem informando que o serviço se recuperou.

## Exemplo de mensagem

```txt
Down Detector at Home

Service may be DOWN
URL: https://example.com
Status: No status
Error: Connection timeout
Time: 2026-05-19 12:00:00
```

## Uso responsável

Este projeto foi feito para monitorar sites e serviços próprios ou que você tem autorização para verificar.

Não use este script para gerar tráfego excessivo, testar carga em serviços de terceiros, burlar limites ou realizar qualquer tipo de comportamento automatizado abusivo.

Use intervalos razoáveis entre as verificações, principalmente ao monitorar serviços externos.

## Observação

Este projeto não tenta substituir uma plataforma completa de monitoramento.

A ideia é simples: verificar se seus sites estão funcionando e avisar no Telegram quando algo sair do ar.