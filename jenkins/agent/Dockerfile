FROM ghcr.io/astral-sh/uv:0.9.26 AS uv

FROM jenkins/inbound-agent:jdk21

USER root

# Install uv
COPY --from=uv /uv /usr/local/bin/uv

# Configure shared Python installation directory
ENV UV_PYTHON_INSTALL_DIR=/opt/python
ENV UV_PYTHON_BIN_DIR=/usr/local/bin

# Install Python 3.12
RUN uv python install 3.12 --default \
    && python3.12 --version

# Return to non-root Jenkins user
USER jenkins