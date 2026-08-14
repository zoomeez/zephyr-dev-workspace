# Upgrading the workflow

All environment builds and smoke tests run in GitHub Actions. A developer workstation should only edit configuration, push commits and pull successful published images.

## Add or remove boards

1. Edit `zephyr-workspace.json`.
2. Add missing board metadata to `board-catalog.json`.
3. Run the resolver unit tests; these do not download or build Zephyr.
4. Push and wait for both architecture jobs and the manifest job.
5. Pull `ghcr.io/zoomeez/zephyr-dev-workspace:4.4.2` and reopen the devcontainer.

Use `extra.projects`, `extra.toolchains` and `extra.blobs` for dependencies not implied by board identity.

## Zephyr or SDK

1. Update the core image's Zephyr revision and published tags in `zephyr-dev-base`.
2. Push and wait for both `core` and `full` multi-architecture manifests.
3. Update `ZEPHYR_CORE_IMAGE` and `ZEPHYR_SDK_VERSION` in this repository's `Containerfile`.
4. Update the workspace image tags in CI and `.devcontainer/devcontainer.json` when changing the public version number.
5. Push and wait for the profile image smoke builds before pulling it locally.

Do not repoint an existing numeric tag to a different Zephyr or SDK release.

## Remote runner

1. Run the runner's Rust checks in its own GitHub Actions workflow.
2. Update `REMOTE_ZEPHYR_RUNNER_REF` in this repository's `Containerfile` to the full successful commit SHA.
3. Push and let the workspace image workflow rebuild and smoke-test the client.

The full SHA prevents a branch update from silently changing flashing code.

## Immutable consumption

The workflow publishes `sha-<short revision>` tags. Projects requiring immutable deployment inputs can replace the numeric devcontainer tag with the corresponding multi-architecture digest after publication.
