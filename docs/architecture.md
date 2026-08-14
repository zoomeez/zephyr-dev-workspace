# Architecture

## Resolution and image ownership

```text
zephyr-dev-base:core-4.4.2
    owns: host packages, West, Python environment, pinned Zephyr repository
              │
              ▼
zephyr-workspace.json + board-catalog.json
    resolve: boards → toolchains + West projects + blobs
              │
              ▼
zephyr-dev-workspace:4.4.2
    owns: selected modules, selected SDK toolchains, blobs, runner client
              │
              ▼
application container
    owns: ephemeral writable overlay
              │
              ├── bind mount: Git application source
              ├── volume: build output
              └── volume: ccache
```

The core image is intentionally incomplete. GitHub Actions resolves the committed workspace profile and supplies those deterministic values as build arguments to `Containerfile`. The published workspace image is complete and is the only image opened by end users.

## Why board requirements use a catalog

A Zephyr board target reliably identifies its CPU architecture and vendor HAL, but it cannot describe every application dependency. Kconfig may activate networking, TLS, storage, bootloaders or external modules after the environment has already been provisioned.

`board-catalog.json` therefore records reviewed minimum requirements for supported boards. `zephyr-workspace.json` provides explicit `extra` lists for application-specific dependencies. CI smoke-builds one declared board on both host architectures.

The resolver rejects unknown boards, duplicate declarations and a smoke board outside the declared set. It emits sorted unions so identical inputs always produce identical build arguments.

## West project filtering

The resolver emits a deny-all filter followed by explicit project activations:

```text
-.*,+hal_espressif
```

West applies the last matching expression, leaving only catalogued and explicitly added projects active. The Zephyr manifest repository itself is already present in the core image.

## Why the runner is split

The Linux client is built into the published workspace image in CI. The host daemon remains on macOS because USB discovery, VID/PID identity, reset behavior and host drivers terminate there. The bridge transmits normalized Zephyr runner requests, not raw USB traffic or arbitrary shell commands.

## Local storage

Podman downloads the native architecture from the multi-architecture workspace manifest. Projects sharing that image reuse its immutable layers. Only build output and ccache are stored in named writable volumes; SDK and West installation never run during devcontainer creation.

Layer reuse is local to one Podman machine. A second machine pulls the image independently from GHCR.

## Reproducibility

- The core image pins Zephyr and West setup inputs.
- The workspace image pins the SDK version and remote runner commit.
- Board and additional requirements are committed JSON inputs.
- Per-commit `sha-<revision>` image tags are published alongside the convenient numeric tag.
- Application builds record runner metadata in `build/zephyr/runners.yaml`.
