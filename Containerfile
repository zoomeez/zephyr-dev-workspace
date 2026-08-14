ARG ZEPHYR_CORE_IMAGE=ghcr.io/zoomeez/zephyr-dev-base:core-4.4.2

FROM rust:1.96-bookworm AS runner-builder

ARG REMOTE_ZEPHYR_RUNNER_REF=1b69f9dd38d08c6a98c7b529a022e29d9acf3e96

RUN git clone https://github.com/zoomeez/remote-zephyr-runner.git /src/remote-zephyr-runner \
    && cd /src/remote-zephyr-runner \
    && git checkout --detach "${REMOTE_ZEPHYR_RUNNER_REF}" \
    && cargo build --locked --release --bin zephyr-runner-client

FROM ${ZEPHYR_CORE_IMAGE}

ARG ZEPHYR_SDK_VERSION=1.0.1
ARG ZEPHYR_SDK_TOOLCHAINS
ARG WEST_PROJECT_FILTER
ARG ZEPHYR_BLOBS

USER vscode

RUN test -n "${ZEPHYR_SDK_TOOLCHAINS}" \
    && test -n "${WEST_PROJECT_FILTER}" \
    && cd /opt/zephyrproject \
    && west config manifest.project-filter -- "${WEST_PROJECT_FILTER}" \
    && west update -o=--depth=1 -n \
    && west packages pip --install \
    && for blob in ${ZEPHYR_BLOBS}; do west blobs --auto-accept fetch "${blob}"; done \
    && west zephyr-export

USER root

RUN cd /opt/zephyrproject/zephyr \
    && read -r -a toolchains <<< "${ZEPHYR_SDK_TOOLCHAINS}" \
    && west sdk install \
        --version "${ZEPHYR_SDK_VERSION}" \
        --install-dir "/opt/zephyr-sdk-${ZEPHYR_SDK_VERSION}" \
        --gnu-toolchains "${toolchains[@]}" \
    && chown -R vscode:vscode "/opt/zephyr-sdk-${ZEPHYR_SDK_VERSION}"

COPY --from=runner-builder \
    /src/remote-zephyr-runner/target/release/zephyr-runner-client \
    /usr/local/bin/zephyr-runner-client

USER vscode

WORKDIR /workspaces

LABEL org.opencontainers.image.source="https://github.com/zoomeez/zephyr-dev-workspace"
LABEL org.opencontainers.image.description="Board-profiled Zephyr development workspace"
