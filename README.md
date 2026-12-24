# Поддержка магазина онлайн-курсов

Учебный проект на Python 3.12. Сегодня в магазине 15 декабря 2026. Email служит идентификатором без пароля. Используйте только учебные данные. Чат и логи содержат адреса и сведения о заказах.

## Запуск с чистого клона

Нужны Linux (например, Ubuntu под WSL2), Docker Engine, Docker Compose v2.30
или новее, NVIDIA GPU с рабочим драйвером и NVIDIA Container Toolkit,
настроенный для Docker. Ollama и Python входят в образы.
При первом запуске нужен интернет для сборки и скачивания модели. Веса
`qwen3:8b` занимают около 5,2 ГБ, также понадобится место для образов и данных.

В каталоге репозитория выполните

```bash
docker compose up --build -d
```

Compose запускает Ollama с доступом к NVIDIA GPU. Ollama скачивает
`qwen3:8b` в постоянный том `ollama`. Чат стартует, когда Ollama
подтвердит доступность модели. При следующем запуске используются веса из тома.
Чат и eval обращаются к `http://ollama:11434` внутри сети Compose.
Следить за загрузкой можно через `docker compose logs -f ollama`.
Первый запуск может занять несколько минут. В выводе `docker compose ps`
дождитесь состояния `healthy` у Ollama и `Up` у чата.

Откройте [чат](http://127.0.0.1:8501). Пример запроса — «anna.belova@example.com Верни деньги за A-107». Проверьте сумму 7920 ₽ и нажмите «Подтвердить» или «Отменить». «Новый диалог» очищает историю и адрес. Изменения в базе сохраняются.

## Проверки и оценка

```bash
docker compose exec -T chat python -m pytest -q -p no:cacheprovider
docker compose exec -T chat python -m eval.run --smoke
docker compose exec ollama ollama ps
```

Сразу после запроса посмотрите колонку `PROCESSOR`. Значение `100% GPU`
означает, что модель размещена на GPU целиком. Смешанное значение показывает
частичную выгрузку на GPU. Команда `nvidia-smi` в Ubuntu показывает
память и загрузку GPU во время генерации. Если список моделей пуст,
повторите запрос и проверьте его снова.

Полный eval запускается в уже поднятом стеке той же командой без `--smoke`.

```bash
docker compose exec -T chat python -m eval.run
```

Eval использует отдельную БД в памяти для каждого сценария. Повторный запуск
заменяет файлы результатов в томе `logs`. Если нужны обе версии, скопируйте
предыдущие файлы до запуска. Чтобы сохранить свежие результаты отдельно
от исходных экспериментов, выполните

```bash
mkdir -p eval-export
docker compose cp chat:/project/artifacts/eval.jsonl eval-export/
docker compose cp chat:/project/artifacts/before.jsonl eval-export/
docker compose cp chat:/project/artifacts/smoke.json eval-export/
```

Трейсы чата лежат в томе `logs` в файле `chat.jsonl`.
База чата хранится в томе `database` и инициализируется из `shop/shop.sql`.
При штатной остановке через `docker compose stop` тома сохраняются.
Результаты предыдущих проверок описаны в [отчёте](REPORT.md).
