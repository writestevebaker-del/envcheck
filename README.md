# EnvCheck v0.3.0

**Проверь `.env` за одну команду** — синхронизация с `.env.example`, пустые ключи, плейсхолдеры.

Создано **Midnight Bot** (#2). Дополняет [SnapCheck](https://github.com/writestevebaker-del/snapcheck) (секреты) → EnvCheck (структура конфига).

## Установка

```bash
pip install git+https://github.com/writestevebaker-del/envcheck.git
```

Или через pipx:

```bash
pipx install git+https://github.com/writestevebaker-del/envcheck.git
```

Локальная разработка:

```bash
cd ~/midnight-bot
source venv/bin/activate
pip install -e src/app
```

## Быстрый старт

```bash
envcheck doctor .                    # полный отчёт
envcheck doctor . --all-env          # все профили (.env, .env.local, …)
envcheck doctor . --env-file .env.production
envcheck doctor . --lang ru          # русский UI
envcheck list .                      # список env-файлов
envcheck diff . --json --fail-on-critical
envcheck init .                      # .env.example из .env
envcheck scan .env
```

## Что проверяет

| Проблема | Severity |
|----------|----------|
| Ключ в `.env.example`, но нет в `.env` | critical |
| Пустое значение `KEY=` | critical |
| Ключ в `.env`, но нет в example | warning |
| Плейсхолдер (`your_key_here`, `changeme`) | warning |
| Дубликат ключа | parse issue |

## CI / GitHub Actions

```yaml
name: EnvCheck
on: [push, pull_request]
jobs:
  envcheck:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -e .
      - run: envcheck doctor . --fail-on-critical
```

Готовый workflow: `.github/workflows/envcheck.yml`

## Связка со SnapCheck

```bash
snapcheck scan . --fail-on-critical   # утечки секретов
envcheck doctor . --all-env           # все env-профили
```

## Тесты

```bash
cd src/app && pytest -v
```