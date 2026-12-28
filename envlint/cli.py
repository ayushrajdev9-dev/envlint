"""Command-line interface for envlint."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Sequence

from . import __version__
from .core import lint_env


def _cmd_check(args: argparse.Namespace) -> int:
    env_text = Path(args.env_file).read_text(encoding="utf-8")
    example_text = Path(args.example).read_text(encoding="utf-8") if args.example else None
    issues = lint_env(env_text, example_text, strict_placeholders=args.strict)

    if args.format == "json":
        print(
            json.dumps(
                {
                    "errors": sum(1 for i in issues if i.severity == "error"),
                    "warnings": sum(1 for i in issues if i.severity == "warning"),
                    "issues": [
                        {
                            "severity": i.severity,
                            "code": i.code,
                            "line": i.line,
                            "key": i.key,
                            "message": i.message,
                        }
                        for i in issues
                    ],
                },
                indent=2,
            )
        )
    else:
        if not issues:
            print("OK: no .env issues found.")
        else:
            for issue in issues:
                loc = f"line {issue.line}: " if issue.line else ""
                print(f"[{issue.severity.upper():<7}] {issue.code} {loc}{issue.message}")
            err_c = sum(1 for i in issues if i.severity == "error")
            warn_c = sum(1 for i in issues if i.severity == "warning")
            print(f"\nFound {err_c} error(s), {warn_c} warning(s).")

    has_err = any(i.severity == "error" for i in issues)
    if has_err or (args.fail_on_warning and issues):
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="envlint",
        description="Zero-dependency .env contract validator and .env.example drift checker.",
    )
    parser.add_argument("--version", action="version", version=f"envlint {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Validate a .env file")
    p_check.add_argument("env_file", nargs="?", default=".env")
    p_check.add_argument("-e", "--example", help="Compare against .env.example")
    p_check.add_argument("--strict", action="store_true", help="Treat placeholder values as errors")
    p_check.add_argument("--fail-on-warning", action="store_true")
    p_check.add_argument("--format", choices=["text", "json"], default="text")
    p_check.set_defaults(func=_cmd_check)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except OSError as exc:
        print(f"envlint: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
