FROM ghcr.io/astral-sh/uv:0.9.26 AS uv

FROM moby/buildkit:v0.33.0-rootless AS buildkit

FROM aquasec/trivy:0.70.0 AS trivy

FROM jenkins/inbound-agent:jdk21

USER root

# Install uv
COPY --from=uv /uv /usr/local/bin/uv

# Install BuildKit client
COPY --from=buildkit /usr/bin/buildctl /usr/local/bin/buildctl

# Install Trivy vulnerability scanner
COPY --from=trivy /usr/local/bin/trivy /usr/local/bin/trivy

# Install Skopeo for container registry operations
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        skopeo=1.18.0+ds1-1+b5 \
    && rm -rf /var/lib/apt/lists/*

# Configure shared Python installation directory
ENV UV_PYTHON_INSTALL_DIR=/opt/python
ENV UV_PYTHON_BIN_DIR=/usr/local/bin

# Install Python 3.12
RUN uv python install 3.12 --default \
    && python3.12 --version

# Verify installed build and security tools
RUN buildctl --version \
    && trivy --version \
    && skopeo --version

# Return to non-root Jenkins user
USER jenkins
