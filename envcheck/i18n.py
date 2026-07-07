"""Internationalization — en / ru."""

from __future__ import annotations

import os
from typing import Any

SUPPORTED = frozenset({"en", "ru"})

_MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "report.title": "EnvCheck — .env Health Report",
        "report.health_score": "Health Score",
        "report.env": ".env",
        "report.env_example": ".env.example",
        "report.not_found": "(not found)",
        "report.summary": "Summary",
        "report.missing_keys": "Missing keys",
        "report.extra_keys": "Extra keys",
        "report.empty_values": "Empty values",
        "report.placeholders": "Placeholders",
        "report.findings": "Findings",
        "report.healthy": ".env looks healthy",
        "report.recommendations": "Recommendations",
        "rec.missing": "Add missing keys to .env (copy from .env.example)",
        "rec.empty": "Fill empty values or remove unused keys",
        "rec.extra": "Document extra keys in .env.example",
        "rec.placeholder": "Replace placeholders with real values",
        "report.fix_critical": "Fix critical issues before deploy",
        "report.ready": "Ready for onboarding",
        "finding.missing": "Missing in .env (documented in .env.example)",
        "finding.extra": "In .env but not in .env.example",
        "finding.empty": "Empty value",
        "finding.placeholder": "Looks like a placeholder, not a real value",
        "report.profile": "Profile",
        "report.all_env_header": "All environment profiles",
        "cli.err_not_dir": "Error: not a directory: {path}",
        "cli.err_no_env": "Error: no {env_file} or .env.example found",
        "cli.err_no_file": "Error: file not found: {path}",
        "cli.no_env_files": "No known .env files found (.env, .env.local, …)",
        "scan.header": "EnvCheck scan: {path}",
        "scan.keys": "Keys",
        "scan.issues": "Issues",
    },
    "ru": {
        "report.title": "EnvCheck — отчёт о .env",
        "report.health_score": "Оценка здоровья",
        "report.env": ".env",
        "report.env_example": ".env.example",
        "report.not_found": "(не найден)",
        "report.summary": "Сводка",
        "report.missing_keys": "Отсутствующие ключи",
        "report.extra_keys": "Лишние ключи",
        "report.empty_values": "Пустые значения",
        "report.placeholders": "Плейсхолдеры",
        "report.findings": "Находки",
        "report.healthy": ".env в порядке",
        "report.recommendations": "Рекомендации",
        "rec.missing": "Добавь ключи в .env (скопируй из .env.example)",
        "rec.empty": "Заполни пустые значения или удали лишние ключи",
        "rec.extra": "Документируй лишние ключи в .env.example",
        "rec.placeholder": "Замени плейсхолдеры на реальные значения",
        "report.fix_critical": "Исправь критичное перед деплоем",
        "report.ready": "Готово к onboarding",
        "finding.missing": "Нет в .env (есть в .env.example)",
        "finding.extra": "В .env, но нет в .env.example",
        "finding.empty": "Пустое значение",
        "finding.placeholder": "Похоже на плейсхолдер, не реальное значение",
        "report.profile": "Профиль",
        "report.all_env_header": "Все env-профили",
        "cli.err_not_dir": "Ошибка: не каталог: {path}",
        "cli.err_no_env": "Ошибка: нет {env_file} или .env.example",
        "cli.err_no_file": "Ошибка: файл не найден: {path}",
        "cli.no_env_files": "Известные .env файлы не найдены",
        "scan.header": "EnvCheck scan: {path}",
        "scan.keys": "Ключей",
        "scan.issues": "Проблем",
    },
}

_current_locale = "en"


def _normalize(lang: str | None) -> str | None:
    if not lang or lang == "auto":
        return None
    val = lang.strip().lower()
    if val.startswith("ru"):
        return "ru"
    if val.startswith("en"):
        return "en"
    return val if val in SUPPORTED else None


def detect_locale() -> str:
    for var in ("ENVCHECK_LANG", "LC_ALL", "LANG"):
        raw = os.environ.get(var)
        lang = _normalize(raw)
        if lang:
            return lang
    return "en"


def set_locale(lang: str) -> str:
    global _current_locale
    resolved = _normalize(lang) or detect_locale()
    _current_locale = resolved if resolved in SUPPORTED else "en"
    return _current_locale


def get_locale() -> str:
    return _current_locale


def t(key: str, **kwargs: Any) -> str:
    table = _MESSAGES.get(_current_locale) or _MESSAGES["en"]
    template = table.get(key) or _MESSAGES["en"].get(key) or key
    if kwargs:
        try:
            return template.format(**kwargs)
        except (KeyError, ValueError):
            return template
    return template


def finding_message(kind: str) -> str:
    return t(f"finding.{kind}")