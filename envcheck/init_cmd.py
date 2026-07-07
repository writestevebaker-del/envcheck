"""Scaffold .env.example from existing .env."""

from __future__ import annotations

from pathlib import Path

from envcheck.parser import parse_env_file

TEMPLATE_HEADER = """# EnvCheck — environment template
# Copy to .env and fill in real values: cp .env.example .env
"""


def run_init(target: Path, *, force: bool = False) -> int:
    target = target.resolve()
    env = target / ".env"
    example = target / ".env.example"

    if example.exists() and not force:
        print(f"Already exists: {example}")
        return 1

    if env.is_file():
        entries, _ = parse_env_file(env)
        lines = [TEMPLATE_HEADER.strip(), ""]
        for entry in entries:
            lines.append(f"{entry.key}=")
        example.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Created {example} from .env ({len(entries)} keys)")
        return 0

    example.write_text(
        TEMPLATE_HEADER + "\nAPI_KEY=\nDB_HOST=localhost\nPORT=8080\n",
        encoding="utf-8",
    )
    print(f"Created default {example}")
    return 0