"""Compare .env against .env.example."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from envcheck.parser import EnvEntry, is_empty, is_placeholder, parse_env_file


@dataclass(frozen=True)
class KeyFinding:
    key: str
    severity: str  # critical, warning, info
    kind: str
    message: str


@dataclass(frozen=True)
class EnvDiff:
    env_path: Path | None
    example_path: Path | None
    missing: list[str]
    extra: list[str]
    empty_keys: list[str]
    placeholder_keys: list[str]
    findings: list[KeyFinding]


def _entries_map(entries: list[EnvEntry]) -> dict[str, EnvEntry]:
    return {e.key: e for e in entries}


def compare_env_files(
    env_path: Path | None,
    example_path: Path | None,
) -> EnvDiff:
    env_entries: list[EnvEntry] = []
    example_entries: list[EnvEntry] = []

    if env_path and env_path.is_file():
        env_entries, _ = parse_env_file(env_path)
    if example_path and example_path.is_file():
        example_entries, _ = parse_env_file(example_path)

    env_map = _entries_map(env_entries)
    example_map = _entries_map(example_entries)

    example_keys = set(example_map)
    env_keys = set(env_map)

    missing = sorted(example_keys - env_keys)
    extra = sorted(env_keys - example_keys)
    empty_keys = sorted(k for k, e in env_map.items() if is_empty(e.value))
    placeholder_keys = sorted(
        k for k, e in env_map.items() if e.value and is_placeholder(e.value)
    )

    findings: list[KeyFinding] = []

    for key in missing:
        findings.append(
            KeyFinding(
                key=key,
                severity="critical",
                kind="missing",
                message="missing",
            )
        )

    for key in extra:
        findings.append(
            KeyFinding(
                key=key,
                severity="warning",
                kind="extra",
                message="extra",
            )
        )

    for key in empty_keys:
        findings.append(
            KeyFinding(
                key=key,
                severity="critical",
                kind="empty",
                message="empty",
            )
        )

    for key in placeholder_keys:
        findings.append(
            KeyFinding(
                key=key,
                severity="warning",
                kind="placeholder",
                message="placeholder",
            )
        )

    return EnvDiff(
        env_path=env_path,
        example_path=example_path,
        missing=missing,
        extra=extra,
        empty_keys=empty_keys,
        placeholder_keys=placeholder_keys,
        findings=findings,
    )


KNOWN_ENV_FILES = (".env", ".env.local", ".env.development", ".env.production")


def find_env_files(root: Path, env_file: str = ".env") -> tuple[Path | None, Path | None]:
    env = root / env_file
    example = root / ".env.example"
    return (
        env if env.is_file() else None,
        example if example.is_file() else None,
    )


def list_env_files(root: Path) -> list[Path]:
    """Return known env files present in project root."""
    root = root.resolve()
    return [root / name for name in KNOWN_ENV_FILES if (root / name).is_file()]


def doctor_project(root: Path, env_file: str = ".env") -> EnvDiff:
    root = root.resolve()
    env_path, example_path = find_env_files(root, env_file)
    return compare_env_files(env_path, example_path)


def doctor_all_env(root: Path) -> list[tuple[str, EnvDiff]]:
    """Run doctor for every known env file in project root."""
    root = root.resolve()
    results: list[tuple[str, EnvDiff]] = []
    for env_path in list_env_files(root):
        diff = doctor_project(root, env_path.name)
        results.append((env_path.name, diff))
    return results