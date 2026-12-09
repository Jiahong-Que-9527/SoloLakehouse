#!/usr/bin/env python3
"""Generate or check local secrets for the Compose reference stack.

`--fill FILE`  replaces every *empty* required secret in FILE with a random
               value (existing values are kept). Used by `make init-env` on a
               freshly copied `.env.secrets`.
`--check FILE` exits non-zero when a required secret is missing, empty, or a
               publicly known default. Used by `make setup` / `make up` before
               any container starts.

Standard library only, so it runs before the virtualenv exists.
"""

from __future__ import annotations

import argparse
import re
import secrets
import sys
from pathlib import Path

# Keys that must hold a unique, non-default value before the stack starts.
REQUIRED_SECRETS: tuple[str, ...] = (
    "MINIO_ROOT_PASSWORD",
    "S3_SECRET_KEY",
    "AWS_SECRET_ACCESS_KEY",
    "POSTGRES_PASSWORD",
    "OPENMETADATA_MYSQL_ROOT_PASSWORD",
    "OPENMETADATA_DB_PASSWORD",
    "AIRFLOW_DB_PASSWORD",
    "OPENMETADATA_AIRFLOW_ADMIN_PASSWORD",
    "SUPERSET_SECRET_KEY",
    "SUPERSET_ADMIN_PASSWORD",
)

# The S3/AWS keys authenticate as the MinIO root user, so they must equal it.
MIRRORS_MINIO_ROOT: tuple[str, ...] = ("S3_SECRET_KEY", "AWS_SECRET_ACCESS_KEY")

# Values that shipped publicly in v2.6.1 or in upstream quickstarts.
KNOWN_PUBLIC_DEFAULTS: frozenset[str] = frozenset(
    {
        "admin",
        "password",
        "postgres",
        "sololakehouse",
        "sololakehouse123",
        "openmetadata_password",
        "airflow_pass",
        "minioadmin",
        "sololakehouse-superset-secret-key-change-me",
        "changeme",
        "change-me",
    }
)

_LINE = re.compile(r"^(?P<key>[A-Za-z_][A-Za-z0-9_]*)=(?P<value>.*)$")


def _parse(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw in text.splitlines():
        match = _LINE.match(raw.strip())
        if match:
            values[match["key"]] = match["value"].strip().strip("'\"")
    return values


def _random_value(key: str) -> str:
    # Hex keeps the value safe in .env files, URLs and SQL literals.
    return secrets.token_hex(32 if key == "SUPERSET_SECRET_KEY" else 24)


def fill(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    current = _parse(text)
    generated: dict[str, str] = {}
    for key in REQUIRED_SECRETS:
        if current.get(key):
            continue
        if key in MIRRORS_MINIO_ROOT:
            continue
        generated[key] = _random_value(key)
    minio_root = generated.get("MINIO_ROOT_PASSWORD") or current.get("MINIO_ROOT_PASSWORD", "")
    for key in MIRRORS_MINIO_ROOT:
        if not current.get(key):
            generated[key] = minio_root

    lines = text.splitlines()
    seen: set[str] = set()
    for index, raw in enumerate(lines):
        match = _LINE.match(raw.strip())
        if match and match["key"] in generated:
            lines[index] = f"{match['key']}={generated[match['key']]}"
            seen.add(match["key"])
    for key in REQUIRED_SECRETS:
        if key in generated and key not in seen:
            lines.append(f"{key}={generated[key]}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if generated:
        print(f"Generated random local values in {path}: {', '.join(sorted(generated))}")
    else:
        print(f"All required secrets already set in {path}; nothing generated.")
    return 0


def check(path: Path) -> int:
    if not path.exists():
        print(f"{path} not found; run `make init-env` first.", file=sys.stderr)
        return 1
    current = _parse(path.read_text(encoding="utf-8"))
    problems: list[str] = []
    for key in REQUIRED_SECRETS:
        value = current.get(key, "")
        if not value:
            problems.append(f"{key} is missing or empty")
        elif value.lower() in KNOWN_PUBLIC_DEFAULTS:
            problems.append(f"{key} uses a publicly known default value")
    minio_root = current.get("MINIO_ROOT_PASSWORD", "")
    for key in MIRRORS_MINIO_ROOT:
        value = current.get(key, "")
        if value and minio_root and value != minio_root:
            problems.append(f"{key} must equal MINIO_ROOT_PASSWORD (MinIO root credential)")
    if problems:
        print(f"Refusing to start: insecure secrets in {path}:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        print(
            "Set unique values in .env.secrets (or delete .env and run `make init-env` "
            "on a fresh checkout to generate them), then re-run.",
            file=sys.stderr,
        )
        return 1
    print(f"Secrets check passed for {path} ({len(REQUIRED_SECRETS)} keys).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--fill", type=Path, metavar="FILE")
    group.add_argument("--check", type=Path, metavar="FILE")
    args = parser.parse_args()
    if args.fill is not None:
        return fill(args.fill)
    return check(args.check)


if __name__ == "__main__":
    raise SystemExit(main())
