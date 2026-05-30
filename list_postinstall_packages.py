#!/usr/bin/env python3
"""List npm packages that define a postinstall lifecycle script."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable


def warn(message: str) -> None:
    print(f"warning: {message}", file=sys.stderr)


def iter_package_json_files(root: Path) -> Iterable[Path]:
    direct_package_json = root / "package.json"
    if direct_package_json.is_file():
        yield direct_package_json

    node_modules_dirs: list[Path] = []
    if root.name == "node_modules":
        node_modules_dirs.append(root)

    node_modules_dirs.extend(
        path for path in root.rglob("node_modules") if path.is_dir()
    )

    seen: set[Path] = set()
    for node_modules_dir in node_modules_dirs:
        try:
            resolved_node_modules_dir = node_modules_dir.resolve()
        except OSError as exc:
            warn(f"cannot access {node_modules_dir}: {exc}")
            continue

        if resolved_node_modules_dir in seen:
            continue
        seen.add(resolved_node_modules_dir)

        try:
            entries = sorted(node_modules_dir.iterdir(), key=lambda path: path.name)
        except OSError as exc:
            warn(f"cannot read {node_modules_dir}: {exc}")
            continue

        for entry in entries:
            if not entry.is_dir():
                continue

            if entry.name.startswith("@"):
                try:
                    scoped_entries = sorted(entry.iterdir(), key=lambda path: path.name)
                except OSError as exc:
                    warn(f"cannot read {entry}: {exc}")
                    continue

                for scoped_entry in scoped_entries:
                    if scoped_entry.is_dir():
                        package_json = scoped_entry / "package.json"
                        if package_json.is_file():
                            yield package_json
                continue

            package_json = entry / "package.json"
            if package_json.is_file():
                yield package_json


def load_package_json(path: Path) -> dict[str, object] | None:
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        warn(f"invalid JSON in {path}: {exc}")
        return None
    except OSError as exc:
        warn(f"cannot read {path}: {exc}")
        return None

    if not isinstance(data, dict):
        warn(f"expected JSON object in {path}")
        return None
    return data


def package_label(data: dict[str, object]) -> str:
    name = data.get("name")
    version = data.get("version")

    safe_name = name if isinstance(name, str) and name else "(unknown)"
    safe_version = version if isinstance(version, str) and version else "(unknown)"
    return f"{safe_name}@{safe_version}"


def has_postinstall(data: dict[str, object]) -> bool:
    scripts = data.get("scripts")
    if not isinstance(scripts, dict):
        return False

    postinstall = scripts.get("postinstall")
    return isinstance(postinstall, str)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="List package.json files that define scripts.postinstall."
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Project, node_modules, or package directory to scan.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    args = parse_args(argv)
    root = args.directory

    if not root.exists() or not root.is_dir():
        print(f"error: directory does not exist: {root}", file=sys.stderr)
        return 2

    for package_json in iter_package_json_files(root):
        data = load_package_json(package_json)
        if data is None or not has_postinstall(data):
            continue

        print(f"{package_label(data)}\t{package_json.resolve()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
