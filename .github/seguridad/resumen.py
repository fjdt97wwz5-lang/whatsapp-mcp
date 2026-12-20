#!/usr/bin/env python3
"""Resumen en español de gitleaks o Trivy para la pestaña Summary de GitHub Actions.

Nunca escribe el valor de un secreto: solo tipo, archivo, línea y commit.
Uso:
  resumen.py gitleaks <informe.json> <si|no>
  resumen.py trivy <informe.json> <si|no>
  resumen.py trivy-bloquea <informe.json> <GRAVEDADES>   (sale con 1 si hay alguna)
"""
import json
import os
import sys
from collections import Counter

ORDEN = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "UNKNOWN": 4}


def leer(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def escribir(lineas):
    texto = "\n".join(lineas) + "\n"
    destino = os.environ.get("GITHUB_STEP_SUMMARY")
    if destino:
        with open(destino, "a", encoding="utf-8") as f:
            f.write(texto)
    print(texto)


def gitleaks(datos, ubicacion):
    hallazgos = datos or []
    lineas = ["## Secretos (gitleaks, todo el historial)", ""]
    if not hallazgos:
        lineas.append("Sin contraseñas ni claves encontradas.")
        return escribir(lineas)
    por_tipo = Counter(h.get("RuleID", "?") for h in hallazgos)
    archivos = {h.get("File", "?") for h in hallazgos}
    lineas.append(f"**{len(hallazgos)} hallazgo(s)** en {len(archivos)} archivo(s). "
                  "El valor no se muestra nunca.")
    lineas.append("")
    for tipo, n in por_tipo.most_common():
        lineas.append(f"- {tipo}: {n}")
    if ubicacion == "si":
        lineas += ["", "| Tipo | Archivo:línea | Commit | Fecha | Huella para .gitleaksignore |",
                   "|---|---|---|---|---|"]
        for h in hallazgos[:200]:
            lineas.append(
                f"| {h.get('RuleID','?')} | {h.get('File','?')}:{h.get('StartLine','?')} | "
                f"{str(h.get('Commit',''))[:8]} | {str(h.get('Date',''))[:10]} | "
                f"`{h.get('Fingerprint','')}` |")
    else:
        lineas += ["", "Repo público: no se publica dónde está cada hallazgo. "
                   "Revisa en privado (ver .github/seguridad/LEEME.md)."]
    escribir(lineas)


def vulns(datos):
    for res in (datos or {}).get("Results") or []:
        for v in res.get("Vulnerabilities") or []:
            yield res.get("Target", "?"), v
        for m in res.get("Misconfigurations") or []:
            if m.get("Status", "FAIL") == "FAIL":
                yield res.get("Target", "?"), m


def trivy(datos, ubicacion):
    items = list(vulns(datos))
    lineas = ["## Librerías y configuración (Trivy)", ""]
    if not items:
        lineas.append("Sin fallos conocidos en las gravedades revisadas.")
        return escribir(lineas)
    cuenta = Counter(i[1].get("Severity", "UNKNOWN") for i in items)
    lineas.append("Gravedad: " + ", ".join(
        f"{g} {cuenta[g]}" for g in sorted(cuenta, key=lambda g: ORDEN.get(g, 9))))
    lineas += ["", "| Gravedad | Dónde | Fallo | Paquete | Versión | Arreglo |", "|---|---|---|---|---|---|"]
    items.sort(key=lambda i: ORDEN.get(i[1].get("Severity", "UNKNOWN"), 9))
    for destino, v in items[:150]:
        donde = destino if ubicacion == "si" else "-"
        lineas.append(
            f"| {v.get('Severity','?')} | {donde} | {v.get('VulnerabilityID') or v.get('ID','?')} | "
            f"{v.get('PkgName', v.get('Title',''))[:60]} | {v.get('InstalledVersion','')} | "
            f"{v.get('FixedVersion', v.get('Resolution',''))[:60]} |")
    if len(items) > 150:
        lineas.append(f"\n… y {len(items) - 150} más.")
    escribir(lineas)


def trivy_bloquea(datos, gravedades):
    lista = {g.strip().upper() for g in gravedades.split(",") if g.strip()}
    n = sum(1 for _, v in vulns(datos) if v.get("Severity") in lista)
    print(f"Fallos que bloquean ({','.join(sorted(lista))}): {n}")
    return 1 if n else 0


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    modo, ruta, arg = sys.argv[1:]
    datos = leer(ruta)
    if modo == "gitleaks":
        gitleaks(datos, arg)
    elif modo == "trivy":
        trivy(datos, arg)
    elif modo == "trivy-bloquea":
        return trivy_bloquea(datos, arg)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
