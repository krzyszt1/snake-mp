FROM python:3.12-bookworm

RUN useradd -m -s /bin/bash -u 1000 vscode \
    && apt-get update && apt-get install -y --no-install-recommends sudo git \
    && echo "vscode ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/vscode \
    && mkdir -p /home/vscode/.vscode-server/data /home/vscode/.cline \
    && chown -R vscode:vscode /home/vscode \
    && rm -rf /var/lib/apt/lists/*
