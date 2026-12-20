#!/usr/bin/env bash
# Busca contraseñas, claves y tokens en TODO el historial del repo. Nunca muestra el secreto (--redact).
set -uo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$dir/ajustes.env"
informe="${RUNNER_TEMP:-/tmp}/gitleaks.json"
extra=()
[ "${MOSTRAR_UBICACION}" = "si" ] && extra+=(--verbose)
gitleaks git --redact --no-banner --exit-code 1 "${extra[@]}" \
  --report-format json --report-path "$informe" .
rc=$?
python3 "$dir/resumen.py" gitleaks "$informe" "${MOSTRAR_UBICACION}"
if [ "$rc" -eq 1 ] && [ "${GITLEAKS_BLOQUEA}" = "si" ]; then
  echo "::error title=gitleaks::Hay contraseñas o claves en el historial. Ver .github/seguridad/LEEME.md"
  exit 1
fi
[ "$rc" -le 1 ] || exit "$rc"
exit 0
