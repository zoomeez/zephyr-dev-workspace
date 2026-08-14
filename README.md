# Zephyr development workspace

A board-profiled Zephyr devcontainer whose complete Linux environment is built and tested in GitHub Actions. End users pull a published image; they do not run `west update`, install an SDK, compile the runner client, or build a container on their workstation.

```text
GitHub Actions                                 macOS + Podman

zephyr-workspace.json                         Zed opens repository
        │                                             │
        ▼                                             ▼
board requirements resolver                   pull published workspace image
        │                                             │
        ├── West project allowlist                     ├── selected Zephyr modules
        ├── SDK toolchain union                        ├── selected SDK toolchains
        └── required blobs                             └── zephyr-runner-client
        │                                             │
        ▼                                             ▼
multi-architecture GHCR image                 build firmware in container
                                                      │
                                                      ▼
                                             flash through macOS host
```

## Published environment

The devcontainer uses:

```text
ghcr.io/zoomeez/zephyr-dev-workspace:4.4.2
```

It is built for `linux/amd64` and `linux/arm64`. The current profile declares `xiao_esp32c3/esp32c3`, so the image contains the RISC-V Zephyr SDK toolchain, Espressif HAL and accepted Espressif blobs rather than every Zephyr architecture and vendor module.

## Prerequisites

- Podman with a running machine
- Zed or another Development Containers-compatible editor
- Rust and `uv` on macOS for the host runner
- A data-capable USB cable

Set Zed's top-level `use_podman` setting to `true`.

## 1. Start the macOS flash host

```sh
git clone https://github.com/zoomeez/remote-zephyr-runner.git
cd remote-zephyr-runner
cargo build --locked --release --bin zephyr-runner-host
uv tool install esptool

export ZEPHYR_RUNNER_TOKEN="$(openssl rand -hex 32)"
export ESPTOOL="$HOME/.local/bin/esptool"
./target/release/zephyr-runner-host \
  --esp-port /dev/cu.usbmodem2101
```

Keep that terminal running. The token must also exist in the environment which starts Zed. Completely quit an existing Zed process before launching it from that shell environment.

```sh
export ZEPHYR_RUNNER_TOKEN="the-token-created-above"
zed .
```

Do not commit the token. The protocol is authenticated but not encrypted; keep port 8765 on trusted local networks.

## 2. Open the published devcontainer

Open this repository in Zed and choose **Open in Container**. Zed pulls the published image named in `.devcontainer/devcontainer.json`; it does not build the workspace image locally.

Inside the container:

```sh
west --version
command -v zephyr-runner-client
echo "$ZEPHYR_BASE"
```

The immutable installation is available at:

```text
/opt/zephyrproject/zephyr
/opt/zephyr-sdk-1.0.1
```

Build products and ccache use named writable volumes.

## 3. Build and flash

```sh
make build
make probe
make flash
```

Defaults target `xiao_esp32c3/esp32c3`. The flash client reads the generated `runners.yaml`; it does not duplicate application addresses or flash geometry in this repository.

## Declare multiple boards

Edit `zephyr-workspace.json`:

```json
{
  "schema": 1,
  "boards": [
    "xiao_esp32c3/esp32c3",
    "nrf52840dk/nrf52840"
  ],
  "smoke_board": "xiao_esp32c3/esp32c3",
  "extra": {
    "toolchains": [],
    "projects": [],
    "blobs": []
  }
}
```

The resolver unions and deduplicates requirements. That example installs both `riscv64-zephyr-elf` and `arm-zephyr-eabi`, plus the Espressif and Nordic projects required by the catalog.

Inspect the resolution without installing anything:

```sh
python3 scripts/workspace_profile.py
python3 -m unittest discover -s tests -v
```

If a board is not yet known, add its toolchains, West projects and blobs to `board-catalog.json`. Application-controlled optional dependencies belong in the `extra` lists because a board name alone cannot reveal features such as MCUboot, filesystems, TLS or an external module.

Push the configuration change and let GitHub Actions build and smoke-test both image architectures. Once the workflow succeeds, refresh the local tag before reopening Zed:

```sh
podman pull ghcr.io/zoomeez/zephyr-dev-workspace:4.4.2
```

Do not run `podman build` for the normal workflow.

## Repository roles

| Repository | Responsibility |
|---|---|
| [`zephyr-dev-base`](https://github.com/zoomeez/zephyr-dev-base) | Publishes the small pinned Zephyr core and the backwards-compatible full image |
| [`remote-zephyr-runner`](https://github.com/zoomeez/remote-zephyr-runner) | Authenticated host/client firmware-flashing bridge |
| [`zephyr-dev-workspace`](https://github.com/zoomeez/zephyr-dev-workspace) | Resolves boards and publishes the ready-to-run profile image |

See [docs/architecture.md](docs/architecture.md) for ownership and caching boundaries and [docs/upgrading.md](docs/upgrading.md) for coordinated upgrades.
