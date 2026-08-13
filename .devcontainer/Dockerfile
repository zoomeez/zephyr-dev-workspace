ARG ZEPHYR_BASE_IMAGE=ghcr.io/zoomeez/zephyr-dev-base:4.4.2

FROM rust:1.96-bookworm AS runner-builder

ARG REMOTE_ZEPHYR_RUNNER_REF=dfcf09e5667c31ad0f55aa43ad555b87bbf3048e

RUN git clone https://github.com/zoomeez/remote-zephyr-runner.git /src/remote-zephyr-runner \
    && cd /src/remote-zephyr-runner \
    && git checkout --detach "${REMOTE_ZEPHYR_RUNNER_REF}" \
    && cargo build --locked --release --bin zephyr-runner-client

FROM ${ZEPHYR_BASE_IMAGE}

COPY --from=runner-builder \
    /src/remote-zephyr-runner/target/release/zephyr-runner-client \
    /usr/local/bin/zephyr-runner-client

USER vscode

LABEL org.opencontainers.image.source="https://github.com/zoomeez/zephyr-dev-workspace"
