# Upgrading the workflow

## Zephyr or SDK

1. Change `ZEPHYR_REVISION`, `ZEPHYR_SDK_VERSION`, and the published numeric tag in `zephyr-dev-base`.
2. Build and test both `linux/amd64` and `linux/arm64` images.
3. Publish the new immutable image tag.
4. Change `ZEPHYR_BASE_IMAGE` in this repository's `.devcontainer/Dockerfile`.
5. Rebuild the devcontainer and run application tests before moving other projects.

Do not repoint an existing numeric tag to substantially different Zephyr content. A project should be able to remain on an older tag while another project upgrades.

## Remote runner

1. Run `cargo fmt`, `cargo clippy`, and `cargo test` in `remote-zephyr-runner`.
2. Publish the runner commit.
3. Update `REMOTE_ZEPHYR_RUNNER_REF` in `.devcontainer/Dockerfile` to the full commit SHA.
4. Rebuild the thin devcontainer image.

The full SHA prevents a branch update from silently changing flashing code on the next rebuild.

## Pinning by image digest

For production or regulated projects, replace the base tag with its multi-architecture digest:

```dockerfile
ARG ZEPHYR_BASE_IMAGE=ghcr.io/zoomeez/zephyr-dev-base@sha256:<digest>
```

Renovate or Dependabot can then propose reviewed digest updates.
