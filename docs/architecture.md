# Architecture

## Ownership boundaries

```text
zephyr-dev-base image
    owns: operating-system packages, Zephyr, modules, SDK, Python environment
              │
              ▼
zephyr-dev-workspace image
    owns: remote runner client and project-specific tools
              │
              ▼
application container
    owns: ephemeral writable overlay
              │
              ├── bind mount: Git application source
              ├── volume: build output
              └── volume: ccache
```

The OCI image manifest refers to content-addressed compressed layers. Podman downloads a layer once per machine and mounts it as a read-only lower filesystem for every derived container. A container's writable upper layer records only additions, changes and whiteouts.

Named volumes are deliberately limited to mutable, disposable data. The old design stored the entire west workspace in a named volume, which made version identity implicit and prevented projects from sharing it as a verified image layer.

## Why the runner is split

The Linux client is ordinary project tooling and is built into the thin devcontainer image. The host daemon remains on macOS because USB discovery, VID/PID identity, native reset behavior and device drivers terminate there. The bridge transmits normalized Zephyr runner requests, not raw USB traffic or arbitrary shell commands.

## Reproducibility

- The base pins a Zephyr release and SDK version.
- The thin image pins the remote runner to a Git commit.
- Application builds record Zephyr runner metadata in `build/zephyr/runners.yaml`.
- An application can pin the base image by digest for stronger supply-chain guarantees.

## Storage scope

Layer reuse is local to a Podman machine's image store. A second Podman machine must pull the image independently. GHCR is the distribution mechanism between machines and developers.
