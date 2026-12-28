"""Parser and linter rules for .env files."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple


_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_PLACEHOLDER_RE = re.compile(
    r"(?i)^(?:changeme|replace_?me|your[_-]?.*|xxx+|todo|example|placeholder|dummy|test123|password|secret|123456)$"
)
_SECRET_KEY_RE = re.compile(r"(?i)(?:SECRET|PASSWORD|PASSWD|TOKEN|API_KEY|PRIVATE_KEY)")


@dataclass
class Issue:
    severity: str  # error | warning
    code: str
    message: str
    line: int = 0
    key: str = ""


def parse_env(text: str) -> Tuple[Dict[str, str], List[Issue]]:
    entries: Dict[str, str] = {}
    issues: List[Issue] = []
    seen_lines: Dict[str, int] = {}

    for line_no, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("export "):
            stripped = stripped[7:].strip()
        if "=" not in stripped:
            issues.append(Issue("error", "ENV001", "Missing '=' in line", line=line_no))
            continue
        key, val = stripped.split("=", 1)
        key = key.strip()
        val = val.strip()
        if not _KEY_RE.match(key):
            issues.append(Issue("error", "ENV002", f"Invalid key name '{key}'", line=line_no, key=key))
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        elif "#" in val and " #" in val:
            val = val.split(" #", 1)[0].rstrip()
        if key in seen_lines:
            issues.append(
                Issue(
                    "warning",
                    "ENV003",
                    f"Duplicate key '{key}' (first defined on line {seen_lines[key]})",
                    line=line_no,
                    key=key,
                )
            )
        else:
            seen_lines[key] = line_no
        entries[key] = val
    return entries, issues


def lint_env(
    env_text: str,
    example_text: str | None = None,
    *,
    strict_placeholders: bool = False,
) -> List[Issue]:
    env_map, issues = parse_env(env_text)

    for key, val in env_map.items():
        if not val:
            issues.append(Issue("warning", "ENV004", f"Empty value for '{key}'", key=key))
        elif _PLACEHOLDER_RE.match(val):
            sev = "error" if strict_placeholders else "warning"
            issues.append(Issue(sev, "ENV005", f"Placeholder value for '{key}'", key=key))
        if _SECRET_KEY_RE.search(key) and 0 < len(val) < 12:
            issues.append(Issue("warning", "ENV006", f"Short secret value for '{key}' (<12 chars)", key=key))
        if key.endswith("_PORT") and val and not val.isdigit():
            issues.append(Issue("error", "ENV007", f"Port key '{key}' is not numeric", key=key))
        if key.endswith("_URL") and val and not re.match(r"^[a-z][a-z0-9+.-]*://", val, re.I):
            issues.append(Issue("error", "ENV008", f"URL key '{key}' is missing a scheme", key=key))

    if example_text is not None:
        example_map, _ = parse_env(example_text)
        for key in sorted(example_map):
            if key not in env_map:
                issues.append(
                    Issue("error", "ENV101", f"Missing required key '{key}' from example", key=key)
                )
        for key in sorted(env_map):
            if key not in example_map:
                issues.append(
                    Issue("warning", "ENV102", f"Undocumented key '{key}' not in example", key=key)
                )
    return issues
