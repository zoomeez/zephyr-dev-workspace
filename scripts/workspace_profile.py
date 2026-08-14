#!/usr/bin/env python3
"""Resolve declared Zephyr boards into deterministic image build inputs."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


class ProfileError(ValueError):
    """The workspace profile is invalid or cannot be resolved."""


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ProfileError(f"cannot read {path}: {error}") from error
    if not isinstance(value, dict):
        raise ProfileError(f"{path} must contain a JSON object")
    return value


def _string_list(value: Any, field: str) -> list[str]:
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item for item in value
    ):
        raise ProfileError(f"{field} must be a list of non-empty strings")
    return value


def resolve(profile: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    if profile.get("schema") != 1 or catalog.get("schema") != 1:
        raise ProfileError("profile and catalog must use schema 1")

    boards = _string_list(profile.get("boards"), "boards")
    if not boards:
        raise ProfileError("boards must contain at least one board target")
    if len(boards) != len(set(boards)):
        raise ProfileError("boards must not contain duplicates")

    catalog_boards = catalog.get("boards")
    if not isinstance(catalog_boards, dict):
        raise ProfileError("catalog boards must be an object")

    extra = profile.get("extra", {})
    if not isinstance(extra, dict):
        raise ProfileError("extra must be an object")

    resolved = {
        "toolchains": set(_string_list(extra.get("toolchains", []), "extra.toolchains")),
        "projects": set(_string_list(extra.get("projects", []), "extra.projects")),
        "blobs": set(_string_list(extra.get("blobs", []), "extra.blobs")),
    }

    for board in boards:
        requirements = catalog_boards.get(board)
        if not isinstance(requirements, dict):
            raise ProfileError(
                f"unknown board {board!r}; add its requirements to board-catalog.json"
            )
        for key in resolved:
            resolved[key].update(
                _string_list(requirements.get(key, []), f"boards.{board}.{key}")
            )

    smoke_board = profile.get("smoke_board", boards[0])
    if smoke_board not in boards:
        raise ProfileError("smoke_board must be one of the declared boards")

    projects = sorted(resolved["projects"])
    project_filter = ["-.*", *(f"+{re.escape(name)}" for name in projects)]
    return {
        "schema": 1,
        "boards": boards,
        "smoke_board": smoke_board,
        "toolchains": sorted(resolved["toolchains"]),
        "projects": projects,
        "blobs": sorted(resolved["blobs"]),
        "west_project_filter": ",".join(project_filter),
    }


def _github_output(resolved: dict[str, Any]) -> str:
    return "\n".join(
        [
            f"boards={' '.join(resolved['boards'])}",
            f"smoke_board={resolved['smoke_board']}",
            f"toolchains={' '.join(resolved['toolchains'])}",
            f"projects={' '.join(resolved['projects'])}",
            f"blobs={' '.join(resolved['blobs'])}",
            f"west_project_filter={resolved['west_project_filter']}",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", type=Path, default=Path("zephyr-workspace.json"))
    parser.add_argument("--catalog", type=Path, default=Path("board-catalog.json"))
    parser.add_argument("--format", choices=("json", "github"), default="json")
    args = parser.parse_args()

    try:
        resolved = resolve(_load_json(args.profile), _load_json(args.catalog))
    except ProfileError as error:
        print(f"workspace profile error: {error}", file=sys.stderr)
        return 2

    if args.format == "github":
        print(_github_output(resolved))
    else:
        print(json.dumps(resolved, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
