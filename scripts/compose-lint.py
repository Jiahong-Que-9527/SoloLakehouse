#!/usr/bin/env python3
"""Lint the Compose reference stack for operational and exposure guardrails.

Rules (each violation is printed; exit code 1 if any):
  restart   every long-running service declares `restart: unless-stopped` or
            `restart: always`; one-shot jobs must say `restart: "no"` explicitly.
  ports     every published port binds 127.0.0.1 (short or long syntax).
  secrets   no `${VAR:-default}` fallback for variables whose name contains
            PASSWORD, SECRET or _PASS (use `${VAR:?message}` instead).

Usage: python scripts/compose-lint.py [compose files...]
Default: docker/docker-compose*.yml (vendor reference copies are not used by
the stack and are skipped).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
LONG_RUNNING_POLICIES = {"unless-stopped", "always"}
# `${VAR:-}` (optional, empty) is fine; `${VAR:-something}` is a hard-coded default.
SECRET_FALLBACK = re.compile(
    r"\$\{(?P<name>[A-Z0-9_]*(?:PASSWORD|SECRET|_PASS)[A-Z0-9_]*):?-(?!\})"
)


class _ComposeLoader(yaml.SafeLoader):
    """SafeLoader that accepts Compose merge tags such as !reset / !override."""


def _construct_compose_tag(loader: yaml.SafeLoader, _suffix: str, node: yaml.Node) -> object:
    if isinstance(node, yaml.MappingNode):
        return loader.construct_mapping(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    return loader.construct_scalar(node)


_ComposeLoader.add_multi_constructor("!", _construct_compose_tag)


def _default_files() -> list[Path]:
    return sorted((REPOSITORY_ROOT / "docker").glob("docker-compose*.yml"))


def _port_is_loopback(port: object) -> bool:
    if isinstance(port, dict):
        return str(port.get("host_ip", "")) == "127.0.0.1"
    text = str(port)
    return text.startswith("127.0.0.1:")


def lint_file(path: Path, inherited: frozenset[str] = frozenset()) -> list[str]:
    problems: list[str] = []
    text = path.read_text(encoding="utf-8")
    try:
        rel = path.resolve().relative_to(REPOSITORY_ROOT)
    except ValueError:
        rel = path

    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("#"):
            continue
        for match in SECRET_FALLBACK.finditer(line):
            problems.append(
                f"{rel}:{lineno}: secrets: ${{{match['name']}:-...}} has a fallback default"
            )

    document = yaml.load(text, Loader=_ComposeLoader) or {}  # noqa: S506 - SafeLoader subclass
    services = document.get("services") or {}
    for name, service in services.items():
        service = service or {}
        restart = service.get("restart")
        # Services already defined in another stack file are overrides
        # (e.g. pinned image tags) and inherit the base restart policy.
        is_override = name in inherited
        if restart is None and not is_override:
            problems.append(
                f"{rel}: service '{name}': restart: no policy declared "
                "(long-running: unless-stopped; one-shot: \"no\")"
            )
        elif restart is not None and str(restart) not in LONG_RUNNING_POLICIES | {"no", "False"}:
            problems.append(f"{rel}: service '{name}': restart: unsupported policy {restart!r}")
        for port in service.get("ports") or []:
            if not _port_is_loopback(port):
                problems.append(
                    f"{rel}: service '{name}': ports: {port!r} is not bound to 127.0.0.1"
                )
    return problems


def main(argv: list[str]) -> int:
    files = [Path(arg) for arg in argv] or _default_files()
    if not files:
        print("compose-lint: no compose files found", file=sys.stderr)
        return 1
    defined: dict[Path, set[str]] = {}
    for path in files:
        doc = yaml.load(path.read_text(encoding="utf-8"), Loader=_ComposeLoader) or {}  # noqa: S506
        defined[path] = set((doc.get("services") or {}).keys())
    base = next((p for p in files if p.name == "docker-compose.yml"), None)
    problems: list[str] = []
    for path in files:
        inherited = frozenset(defined[base]) if base is not None and path != base else frozenset()
        problems.extend(lint_file(path, inherited))
    if problems:
        print("compose-lint: FAILED", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        return 1
    print(f"compose-lint: OK ({len(files)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
