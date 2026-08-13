# Zephyr development workspace

A thin application repository and devcontainer template built on the reusable [`zoomeez/zephyr-dev-base`](https://github.com/zoomeez/zephyr-dev-base) image. Firmware builds inside Linux; USB flashing runs on macOS through [`zoomeez/remote-zephyr-runner`](https://github.com/zoomeez/remote-zephyr-runner).

```text
macOS                                      Podman devcontainer

XIAO ESP32-C3                             application source (writable)
      │                                             │
      ▼                                             ▼
zephyr-runner-host ◄──── authenticated TCP ─── zephyr-runner-client
                                                    │
                                                    ▼
                                  /opt/zephyrproject (image layer)
                                  /opt/zephyr-sdk-*  (image layer)
                                                    │
                                                    ▼
                                  /workspaces/.build (writable volume)
```

## Repository roles

The workflow is split into three independently versioned repositories:

| Repository | Responsibility | Typical update cadence |
|---|---|---|
| [`zephyr-dev-base`](https://github.com/zoomeez/zephyr-dev-base) | Zephyr, west modules, SDK, Python and system packages | Zephyr/SDK upgrades |
| [`remote-zephyr-runner`](https://github.com/zoomeez/remote-zephyr-runner) | Generic authenticated host/client flashing bridge | New flash backends or protocol changes |
| [`zephyr-dev-workspace`](https://github.com/zoomeez/zephyr-dev-workspace) | Thin devcontainer and application source | Application development |

The large Zephyr installation is an OCI image lower layer. Podman stores it once and reuses it across every project based on the same image digest. Project repositories contain only source and project-specific tooling.

## Prerequisites

- Podman with a running machine
- Zed or another Development Containers-compatible editor
- Rust and `uv` on macOS for the host runner
- A data-capable USB cable

## 1. Start the macOS flash host

```sh
git clone https://github.com/zoomeez/remote-zephyr-runner.git
cd remote-zephyr-runner
cargo build --release --bin zephyr-runner-host
uv tool install esptool

export ZEPHYR_RUNNER_TOKEN="$(openssl rand -hex 32)"
export ESPTOOL="$HOME/.local/bin/esptool"
./target/release/zephyr-runner-host \
  --esp-port /dev/cu.usbmodem2101
```

Keep that terminal running. The token must also exist in the environment that launches Zed so the devcontainer receives it:

```sh
export ZEPHYR_RUNNER_TOKEN="the-token-created-above"
zed .
```

Do not commit the token. The protocol is authenticated but not encrypted; keep port 8765 on trusted local networks.

## 2. Open the devcontainer

With Podman selected as Zed's container engine, open this repository and attach using the Development Container action. The first build pulls the shared Zephyr image and builds the small Linux runner client. Later projects reuse the cached base layers.

The immutable installation is available at:

```text
/opt/zephyrproject/zephyr
/opt/zephyr-sdk-1.0.1
```

Application source stays in this repository. Build products and ccache use named writable volumes and do not pollute Git.

## 3. Build and flash

Inside the devcontainer:

```sh
make build
make probe
make flash
```

Defaults target `xiao_esp32c3/esp32c3`. Override them per invocation:

```sh
make build BOARD=qemu_x86
make run BOARD=qemu_x86
```

The flash client reads the generated `runners.yaml`; it does not duplicate the application address or flash geometry in this repository.

## Create another application repository

Use this repository as a GitHub template or copy these paths:

```text
.devcontainer/
app/
Makefile
.gitignore
```

Then update `PROJECT_NAME` and the default `BOARD` in `Makefile`. See [docs/architecture.md](docs/architecture.md) for layer ownership and [docs/upgrading.md](docs/upgrading.md) for coordinated version upgrades.

## Editing Zephyr itself

The shared base is intentionally not a Zephyr development checkout. Container image lower layers are immutable, although a container can create private copy-on-write replacements in its writable overlay. Those replacements are not shared and disappear with the container.

For Zephyr or module development, clone a writable west workspace and point `ZEPHYR_BASE` at it. Do not use container-overlay changes as source control.
