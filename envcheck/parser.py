"""Parse .env files into key-value entries."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_PLACEHOLDER = re.compile(
    r"x{3,}|your[_-]?|placeholder|example|changeme|todo|fixme|insert|replace|dummy|test123",
    re.I,
)


@dataclass(frozen=True)
class EnvEntry:
    key: str
    value: str
    line: int
    raw: str


@dataclass(frozen=True)
class ParseIssue:
    line: int
    kind: str
    message: str


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def parse_env_text(text: str) -> tuple[list[EnvEntry], list[ParseIssue]]:
    entries: list[EnvEntry] = []
    issues: list[ParseIssue] = []
    seen: dict[str, int] = {}

    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()

        if "=" not in line:
            issues.append(ParseIssue(line_no, "invalid", f"No '=' in line: {raw[:40]}"))
            continue

        key, _, value = line.partition("=")
        key = key.strip()
        value = _strip_quotes(value.strip())

        if not key:
            issues.append(ParseIssue(line_no, "invalid", "Empty key"))
            continue

        if key in seen:
            issues.append(ParseIssue(line_no, "duplicate", f"Duplicate key: {key}"))
        seen[key] = line_no

        entries.append(EnvEntry(key=key, value=value, line=line_no, raw=raw))

    return entries, issues


def parse_env_file(path: Path) -> tuple[list[EnvEntry], list[ParseIssue]]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [], [ParseIssue(0, "read_error", str(exc))]
    return parse_env_text(text)


def is_placeholder(value: str) -> bool:
    if not value:
        return False
    return bool(_PLACEHOLDER.search(value))


def is_empty(value: str) -> bool:
    return value == ""