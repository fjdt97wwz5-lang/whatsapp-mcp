#!/usr/bin/env bash
# Descarga gitleaks o trivy en su versión fija y comprueba la huella SHA-256 antes de usarlo.
set -euo pipefail
herramienta="${1:?uso: instalar.sh gitleaks|trivy}"
dir="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$dir/versiones.env"
bin="${RUNNER_TEMP:-/tmp}/seguridad-bin"
mkdir -p "$bin"
case "$herramienta" in
  gitleaks)
    archivo="gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz"
    url="https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/${archivo}"
    huella="$GITLEAKS_SHA256" ;;
  trivy)
    archivo="trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz"
    url="https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/${archivo}"
    huella="$TRIVY_SHA256" ;;
  *) echo "Herramienta desconocida: $herramienta" >&2; exit 2 ;;
esac
tmp="$(mktemp -d)"
curl -fsSL --retry 3 -o "$tmp/$archivo" "$url"
echo "${huella}  $tmp/$archivo" | sha256sum -c -
tar -xzf "$tmp/$archivo" -C "$tmp" "$herramienta"
install -m 0755 "$tmp/$herramienta" "$bin/$herramienta"
rm -rf "$tmp"
echo "$bin" >> "${GITHUB_PATH:-/dev/null}"
"$bin/$herramienta" version
