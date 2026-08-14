#!/usr/bin/env bash
set -euo pipefail

sudo chown "$(id -u):$(id -g)" /workspaces/.build /home/vscode/.cache/ccache

printf '\nZephyr application workspace is ready.\n'
printf 'Published board profile: zephyr-workspace.json\n'
printf 'Zephyr base: %s\n' "${ZEPHYR_BASE}"
printf 'Build: make build\n'
printf 'Flash through the macOS host: make flash\n\n'
