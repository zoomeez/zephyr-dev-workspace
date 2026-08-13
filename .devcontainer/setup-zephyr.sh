#!/usr/bin/env bash
set -euo pipefail

workspace="${ZEPHYR_WORKSPACE:-/workspaces/zephyrproject}"
revision="${ZEPHYR_REVISION:-main}"

# Docker creates named-volume roots as root. Make this development volume
# writable by the non-root devcontainer user before initializing west.
sudo chown "$(id -u):$(id -g)" "${workspace}"

if [[ ! -d "${workspace}/.west" ]]; then
    west init \
        -m https://github.com/zephyrproject-rtos/zephyr \
        --mr "${revision}" \
        "${workspace}"
fi

cd "${workspace}"
west update
west packages pip --install
west zephyr-export

cd "${workspace}/zephyr"
if [[ -n "${ZEPHYR_SDK_TOOLCHAINS:-}" ]]; then
    # A space-separated list makes SDK installation non-interactive and smaller.
    read -r -a toolchains <<< "${ZEPHYR_SDK_TOOLCHAINS}"
    west sdk install --toolchains "${toolchains[@]}"
else
    # Match the Getting Started Guide; west may prompt for SDK/toolchain choices.
    west sdk install
fi

printf '\nZephyr is ready in %s/zephyr\n' "${workspace}"
printf 'Try: cd %s/zephyr && west build -p always -b qemu_x86 samples/hello_world\n' "${workspace}"
