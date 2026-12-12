#!/usr/bin/env bash
# Installs uv and Gitleaks at fixed versions, checking each download against
# its published SHA-256 checksum before installing it. The build workflow runs
# this too, before the agent starts, so the agent can't add a tool here for its
# own build: a tool the project needs goes here before the first build.
# Run once when the Codespace is created (see devcontainer.json).
set -euo pipefail

# The Python project's tool (input-docs/architecture.md, "Language and tools").
UV_VERSION="0.13.13"
# From uv-x86_64-unknown-linux-gnu.tar.gz.sha256 on the uv release page.
UV_SHA256="f5721ccf97321af0b405ca7d615a830a332848e3dfb293bcd93e95c829ab37a9"

# Same version and checksum as the factory's secret scan.
GITLEAKS_VERSION="8.30.1"
GITLEAKS_SHA256="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"

INSTALL_DIR="${INSTALL_DIR:-/usr/local/bin}"
SUDO=""
if [ ! -w "$INSTALL_DIR" ]; then
  SUDO="sudo"
fi

work="$(mktemp --directory)"
trap 'rm --recursive --force "$work"' EXIT
cd "$work"

uv_tarball="uv-x86_64-unknown-linux-gnu.tar.gz"
curl --silent --show-error --fail --location --output "$uv_tarball" \
  "https://github.com/astral-sh/uv/releases/download/${UV_VERSION}/${uv_tarball}"
echo "${UV_SHA256}  ${uv_tarball}" | sha256sum --check
tar --extract --gzip --file "$uv_tarball"
$SUDO install --mode=0755 uv-x86_64-unknown-linux-gnu/uv uv-x86_64-unknown-linux-gnu/uvx "$INSTALL_DIR"
echo "install-tools: uv ${UV_VERSION} installed"

gitleaks_tarball="gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz"
curl --silent --show-error --fail --location --output "$gitleaks_tarball" \
  "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/${gitleaks_tarball}"
echo "${GITLEAKS_SHA256}  ${gitleaks_tarball}" | sha256sum --check
tar --extract --gzip --file "$gitleaks_tarball" gitleaks
$SUDO install --mode=0755 gitleaks "$INSTALL_DIR"
echo "install-tools: gitleaks ${GITLEAKS_VERSION} installed"
