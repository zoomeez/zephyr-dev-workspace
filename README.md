# Zephyr devcontainer

This repository provides an Ubuntu 24.04 devcontainer following Zephyr's
[Getting Started Guide](https://docs.zephyrproject.org/latest/develop/getting_started/).

Open this folder in a devcontainer. On first creation it will:

1. install the documented Ubuntu host dependencies and `west`;
2. create a persistent west workspace at `/workspaces/zephyrproject`;
3. fetch Zephyr and its modules;
4. install Zephyr's Python packages and export its CMake package; and
5. install the Zephyr SDK.

The checkout and modules live in the `zephyr-workspace` Docker volume, so they
are not part of this repository and survive container rebuilds. Initial setup
downloads several gigabytes and can take a while. SDK installation defaults to
the common Arm, RISC-V, and x86-64 toolchains so devcontainer creation remains
non-interactive. Change the space-separated list in
`.devcontainer/devcontainer.json` if your board needs a different toolchain:

```json
"ZEPHYR_SDK_TOOLCHAINS": "arm-zephyr-eabi"
```

After setup, build an emulated sample with:

```sh
cd "$ZEPHYR_WORKSPACE/zephyr"
west build -p always -b qemu_x86 samples/hello_world
west build -t run
```

To use a Zephyr release instead of the default `main` branch, set
`ZEPHYR_REVISION` in `containerEnv` before the volume is initialized. Flashing
physical hardware additionally requires USB/debug-probe passthrough from the
Docker host; that is host- and board-specific.
