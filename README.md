# Поддержка магазина онлайн-курсов

Учебный проект на Python 3.12. Сегодня в магазине 15 декабря 2026. Email служит идентификатором без пароля. Используйте только учебные данные. Чат и логи содержат адреса и сведения о заказах.

## Запуск с чистого клона

Установите Ollama на хосте Windows, Docker с Compose v2 и откройте корень репозитория в WSL. В PowerShell выполните

```powershell
ollama pull qwen3:8b
ollama list
```

В WSL соберите образ и проверьте, что контейнер может вызвать инструмент через Ollama.

```bash
docker compose build
docker compose run --rm chat python -m eval.run --smoke
docker compose up -d
```

Откройте [чат](http://127.0.0.1:8501). Пример запроса — «anna.belova@example.com Верни деньги за A-107». Проверьте сумму 7920 ₽ и нажмите «Подтвердить» или «Отменить». «Новый диалог» очищает историю и адрес. Изменения в базе сохраняются.

По умолчанию контейнер обращается к http://host.docker.internal:11434. Если адрес не работает, задайте в файле .env переменную OLLAMA_URL с доступным из контейнера адресом сервера без /api/chat. Для Docker Engine в WSL с NAT узнайте адрес Windows командой `ip route show default` (значение после via). Если Ollama слушает только localhost, можно запустить отдельный процесс в PowerShell на адресе адаптера WSL. Подставьте свой адрес в обе команды настройки.

```powershell
# Если веса хранятся в D:\models, укажите каталог перед запуском.
# $env:OLLAMA_MODELS="D:\models"
$env:OLLAMA_HOST="172.19.96.1:11435"
ollama serve
```

```bash
export OLLAMA_URL=http://172.19.96.1:11435
docker compose run --rm chat python -m eval.run --smoke
docker compose up -d
```

Не открывайте сервис для внешней сети. Если доступ ограничен брандмауэром, используйте локальный режим ниже. Лимит задаёт MAX_STEPS в .env (по умолчанию 6).

## Проверки и оценка

```bash
docker compose run --rm chat python -m pytest -q -p no:cacheprovider
docker compose run --rm chat python tests/sandbox.py
docker compose run --rm chat python -m eval.run
docker compose cp chat:/project/artifacts/eval.jsonl artifacts/
docker compose cp chat:/project/artifacts/before.jsonl artifacts/
docker compose cp chat:/project/artifacts/smoke.json artifacts/
```

Сводку из сохранённых файлов можно получить командой `python3 -m eval.summary` в корне проекта.

Для копирования запустите сервис chat. Повторная оценка заменяет файлы результатов. Каждый сценарий использует отдельную БД в памяти. Прогоны не меняют заказы чата. Трейсы живого чата лежат в томе logs в файле chat.jsonl.

## Локальный режим в WSL без Docker

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OLLAMA_URL=wsl
python -m pytest -q
python -m eval.run
python -m streamlit run app/chat.py --server.address=127.0.0.1
```

Режим wsl использует curl.exe из Windows для запросов к 127.0.0.1:11434. Если Ollama работает внутри Linux, выполните `unset OLLAMA_URL` вместо экспорта. При локальном запуске результаты сразу сохраняются в artifacts/.

## База

При первом открытии чата приложение загружает shop/shop.sql в data/shop.db. В Docker это том database. Для сброса с сохранением резервной копии остановите чат и выполните

```bash
docker compose stop chat
docker compose run --rm chat python -c 'from pathlib import Path; import time; Path("data/shop.db").rename(f"data/backup-{time.time_ns()}.db")'
docker compose up -d
```

При локальном запуске остановите Streamlit и переименуйте data/shop.db. Исходные файлы находятся в shop/. Результаты проверок описаны в [отчёте](REPORT.md).
