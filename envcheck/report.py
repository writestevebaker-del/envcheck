"""Format EnvCheck results."""

from __future__ import annotations

import json
from dataclasses import asdict

from envcheck import __version__
from envcheck.compare import EnvDiff
from envcheck.i18n import finding_message, get_locale, t
from envcheck.parser import EnvEntry, ParseIssue


def health_score(diff: EnvDiff) -> tuple[int, int, int]:
    critical = sum(1 for f in diff.findings if f.severity == "critical")
    warning = sum(1 for f in diff.findings if f.severity == "warning")
    score = 100
    score -= min(critical * 15, 60)
    score -= min(warning * 5, 25)
    return max(0, score), critical, warning


def diff_to_dict(diff: EnvDiff, *, profile: str | None = None) -> dict:
    score, critical, warning = health_score(diff)
    data = {
        "version": __version__,
        "locale": get_locale(),
        "env": str(diff.env_path) if diff.env_path else None,
        "env_example": str(diff.example_path) if diff.example_path else None,
        "health": {"score": score, "critical": critical, "warning": warning},
        "missing": diff.missing,
        "extra": diff.extra,
        "empty_keys": diff.empty_keys,
        "placeholder_keys": diff.placeholder_keys,
        "findings": [
            {**asdict(f), "message": finding_message(f.kind)}
            for f in diff.findings
        ],
    }
    if profile:
        data["profile"] = profile
    return data


def diff_to_json(diff: EnvDiff, *, indent: int = 2, profile: str | None = None) -> str:
    return json.dumps(diff_to_dict(diff, profile=profile), indent=indent, ensure_ascii=False)


def all_env_to_dict(diffs: list[tuple[str, EnvDiff]]) -> dict:
    profiles = []
    total_critical = 0
    min_score = 100
    for name, diff in diffs:
        score, critical, warning = health_score(diff)
        total_critical += critical
        min_score = min(min_score, score)
        profiles.append({**diff_to_dict(diff, profile=name), "profile": name})
    return {
        "version": __version__,
        "locale": get_locale(),
        "health": {
            "score": min_score,
            "critical": total_critical,
            "profiles": len(profiles),
        },
        "profiles": profiles,
    }


def _format_single_diff(diff: EnvDiff, *, profile: str | None = None) -> list[str]:
    score, critical, warning = health_score(diff)
    lines: list[str] = []

    if profile:
        lines.append(f"  {t('report.profile')}: {profile}")
        lines.append(f"  {t('report.health_score')}: {score}/100  (critical={critical}  warning={warning})")
        lines.append("")
    else:
        lines.append(f"  {t('report.health_score')}: {score}/100  (critical={critical}  warning={warning})")
        lines.append("")

    env_label = diff.env_path.name if diff.env_path else t("report.env")
    if diff.env_path:
        lines.append(f"  {env_label}:  {diff.env_path}")
    else:
        lines.append(f"  {env_label}:  {t('report.not_found')}")
    if diff.example_path:
        lines.append(f"  {t('report.env_example')}:  {diff.example_path}")
    else:
        lines.append(f"  {t('report.env_example')}:  {t('report.not_found')}")

    lines.append("")
    lines.append(f"  {t('report.missing_keys')}:      {len(diff.missing)}")
    lines.append(f"  {t('report.extra_keys')}:        {len(diff.extra)}")
    lines.append(f"  {t('report.empty_values')}:      {len(diff.empty_keys)}")
    lines.append(f"  {t('report.placeholders')}:      {len(diff.placeholder_keys)}")

    if diff.findings:
        lines.append("")
        for f in diff.findings:
            icon = "🔴" if f.severity == "critical" else "🟠" if f.severity == "warning" else "🔵"
            msg = finding_message(f.kind)
            lines.append(f"  {icon} [{f.kind}] {f.key}: {msg}")
    else:
        lines.append("")
        lines.append(f"  ✓ {t('report.healthy')}")

    return lines


def diff_to_text(diff: EnvDiff) -> str:
    score, critical, warning = health_score(diff)
    lines: list[str] = []
    lines.append("╔══════════════════════════════════════════════════╗")
    title = t("report.title")
    pad = max(0, 48 - len(title))
    lines.append(f"║  {title}{' ' * pad}║")
    lines.append("╚══════════════════════════════════════════════════╝")
    lines.append("")
    lines.extend(_format_single_diff(diff))

    if diff.findings:
        lines.append("")
        lines.append(f"─ {t('report.recommendations')} " + "─" * 24)
        if diff.missing:
            lines.append(f"  → {t('rec.missing')}")
        if diff.empty_keys:
            lines.append(f"  → {t('rec.empty')}")
        if diff.extra:
            lines.append(f"  → {t('rec.extra')}")
        if diff.placeholder_keys:
            lines.append(f"  → {t('rec.placeholder')}")

    if critical > 0:
        lines.append("")
        lines.append(f"  🔴 {t('report.fix_critical')}")
    elif score >= 90:
        lines.append("")
        lines.append(f"  🟢 {t('report.ready')}")

    return "\n".join(lines)


def all_env_to_text(diffs: list[tuple[str, EnvDiff]]) -> str:
    lines: list[str] = []
    lines.append("╔══════════════════════════════════════════════════╗")
    title = t("report.all_env_header")
    pad = max(0, 48 - len(title))
    lines.append(f"║  {title}{' ' * pad}║")
    lines.append("╚══════════════════════════════════════════════════╝")
    lines.append("")

    total_critical = 0
    min_score = 100
    for name, diff in diffs:
        score, critical, _ = health_score(diff)
        total_critical += critical
        min_score = min(min_score, score)
        lines.append("─" * 50)
        lines.extend(_format_single_diff(diff, profile=name))

    lines.append("")
    lines.append("─" * 50)
    lines.append(f"  Overall: score={min_score}/100  critical={total_critical}")
    if total_critical > 0:
        lines.append(f"  🔴 {t('report.fix_critical')}")
    else:
        lines.append(f"  🟢 {t('report.ready')}")
    return "\n".join(lines)


def scan_to_text(entries: list[EnvEntry], issues: list[ParseIssue], path: str) -> str:
    lines = [
        t("scan.header", path=path),
        f"  {t('scan.keys')}: {len(entries)}",
        f"  {t('scan.issues')}: {len(issues)}",
    ]
    for issue in issues:
        lines.append(f"  ! line {issue.line} [{issue.kind}] {issue.message}")
    for entry in entries:
        flag = " (empty)" if not entry.value else ""
        val = entry.value[:20] + ("..." if len(entry.value) > 20 else "")
        lines.append(f"  {entry.key}={val}{flag}")
    return "\n".join(lines)