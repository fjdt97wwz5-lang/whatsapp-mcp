#!/usr/bin/env bash
# Revisa librerías con fallos conocidos (vuln) y configuraciones peligrosas (misconfig).
set -uo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$dir/ajustes.env"
informe="${RUNNER_TEMP:-/tmp}/trivy.json"
comun=(fs --quiet --scanners "$TRIVY_ESCANEOS" --skip-dirs "$TRIVY_SALTAR_CARPETAS"
       --ignorefile "$dir/trivyignore")
[ "${TRIVY_SOLO_CON_ARREGLO}" = "si" ] && comun+=(--ignore-unfixed)
trivy "${comun[@]}" --severity "$TRIVY_GRAVEDAD" --format json --output "$informe" . || exit $?
trivy convert --format table --severity "$TRIVY_GRAVEDAD" "$informe" || true
python3 "$dir/resumen.py" trivy "$informe" "${MOSTRAR_UBICACION}"
if [ -n "${TRIVY_BLOQUEA_GRAVEDAD}" ]; then
  if ! python3 "$dir/resumen.py" trivy-bloquea "$informe" "$TRIVY_BLOQUEA_GRAVEDAD"; then
    echo "::error title=Trivy::Hay fallos de gravedad ${TRIVY_BLOQUEA_GRAVEDAD}. Ver el resumen."
    exit 1
  fi
fi
exit 0
