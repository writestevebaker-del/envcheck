"""EnvCheck CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from envcheck import __version__
from envcheck.compare import (
    compare_env_files,
    doctor_all_env,
    doctor_project,
    find_env_files,
    list_env_files,
)
from envcheck.i18n import detect_locale, set_locale, t
from envcheck.parser import parse_env_file
from envcheck.init_cmd import run_init
from envcheck.report import (
    all_env_to_dict,
    all_env_to_text,
    diff_to_json,
    diff_to_text,
    scan_to_text,
)


def _common_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--lang", choices=["auto", "en", "ru"], default="auto")
    return p


def setup_locale(args: argparse.Namespace) -> None:
    lang = None if args.lang == "auto" else args.lang
    set_locale(lang or detect_locale())


def build_parser() -> argparse.ArgumentParser:
    common = _common_parser()
    parser = argparse.ArgumentParser(
        prog="envcheck",
        description="Check .env health — sync with .env.example, empty keys, placeholders.",
        parents=[common],
    )
    parser.add_argument("--version", action="version", version=f"envcheck {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", parents=[common], help="Full .env health report")
    doctor.add_argument("path", type=Path, nargs="?", default=Path("."))
    doctor.add_argument("--all-env", action="store_true", help="Check all env profiles")

    diff = sub.add_parser("diff", parents=[common], help="Compare .env vs .env.example")
    diff.add_argument("path", type=Path, nargs="?", default=Path("."))

    scan = sub.add_parser("scan", parents=[common], help="Scan a single .env file")
    scan.add_argument("file", type=Path)

    for p in (doctor, diff):
        p.add_argument(
            "--env-file",
            default=".env",
            metavar="NAME",
            help="Env file to compare (e.g. .env.local, .env.production)",
        )
        p.add_argument("--json", action="store_true")
        p.add_argument("--fail-on-critical", action="store_true")

    list_cmd = sub.add_parser("list", parents=[common], help="List known .env files")
    list_cmd.add_argument("path", type=Path, nargs="?", default=Path("."))

    init = sub.add_parser("init", parents=[common], help="Create .env.example from .env")
    init.add_argument("path", type=Path, nargs="?", default=Path("."))
    init.add_argument("--force", action="store_true")

    return parser


def _run_diff(
    path: Path,
    *,
    env_file: str,
    as_json: bool,
    fail_on_critical: bool = False,
) -> int:
    path = path.resolve()
    if not path.is_dir():
        print(t("cli.err_not_dir", path=path), file=sys.stderr)
        return 2

    env_path, example_path = find_env_files(path, env_file)
    if not env_path and not example_path:
        print(t("cli.err_no_env", env_file=env_file), file=sys.stderr)
        return 2

    result = compare_env_files(env_path, example_path)
    if as_json:
        print(diff_to_json(result, profile=env_file))
    else:
        print(diff_to_text(result))

    critical = sum(1 for f in result.findings if f.severity == "critical")
    if fail_on_critical and critical > 0:
        return 1
    return 1 if critical > 0 else 0


def _run_doctor_all(
    path: Path,
    *,
    as_json: bool,
    fail_on_critical: bool,
) -> int:
    path = path.resolve()
    if not path.is_dir():
        print(t("cli.err_not_dir", path=path), file=sys.stderr)
        return 2

    diffs = doctor_all_env(path)
    if not diffs:
        print(t("cli.no_env_files"), file=sys.stderr)
        return 2

    if as_json:
        print(json.dumps(all_env_to_dict(diffs), indent=2, ensure_ascii=False))
    else:
        print(all_env_to_text(diffs))

    total_critical = sum(
        1 for _, d in diffs for f in d.findings if f.severity == "critical"
    )
    if fail_on_critical and total_critical > 0:
        return 1
    return 1 if total_critical > 0 else 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    setup_locale(args)

    if args.command == "init":
        return run_init(args.path, force=args.force)

    if args.command == "list":
        path = args.path.resolve()
        if not path.is_dir():
            print(t("cli.err_not_dir", path=path), file=sys.stderr)
            return 2
        found = list_env_files(path)
        if not found:
            print(t("cli.no_env_files"))
            return 0
        for p in found:
            print(p.name)
        return 0

    if args.command == "doctor" and getattr(args, "all_env", False):
        return _run_doctor_all(
            args.path,
            as_json=args.json,
            fail_on_critical=args.fail_on_critical,
        )

    if args.command in {"doctor", "diff"}:
        return _run_diff(
            args.path,
            env_file=args.env_file,
            as_json=getattr(args, "json", False),
            fail_on_critical=getattr(args, "fail_on_critical", False),
        )

    if args.command == "scan":
        file_path = args.file.resolve()
        if not file_path.is_file():
            print(t("cli.err_no_file", path=file_path), file=sys.stderr)
            return 2
        entries, issues = parse_env_file(file_path)
        print(scan_to_text(entries, issues, str(file_path)))
        return 1 if issues else 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())