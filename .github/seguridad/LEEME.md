# Revisión de seguridad automática (gitleaks y Trivy)

Cada vez que se sube un cambio, GitHub revisa este repo solo, con dos herramientas gratuitas y de código abierto.

| Herramienta | Qué busca | Ejemplo cotidiano |
|---|---|---|
| **gitleaks** | Contraseñas, claves de API, tokens o llaves privadas escritas en el código, en todo el historial. | Como revisar que nadie dejó la llave de la casa pegada en la puerta. |
| **Trivy** | Librerías de terceros con fallos de seguridad conocidos, y configuraciones peligrosas (Dockerfile, docker-compose…). | Como el aviso de "retirada del mercado" de un repuesto: si usamos una pieza con defecto conocido, avisa y dice qué versión lo arregla. |

## Cuándo corre

- En cada cambio a la rama principal y a las ramas `version/**`.
- En cada Pull Request.
- Cada lunes a las 6:17 am (Panamá), porque cada semana se publican fallos nuevos en librerías que ya usamos.
- A mano: pestaña **Actions → Seguridad → Run workflow**.

El resultado sale en la pestaña **Actions**, en el resumen (Summary) de cada ejecución, en español. El valor de una contraseña **nunca** se muestra: solo el tipo, el archivo y la línea.

## Qué hacer si sale en rojo

**gitleaks (contraseña o clave encontrada):**
1. Cambiar esa contraseña o clave donde se use (router, servicio, API). Borrarla del código no basta: sigue en el historial.
2. Sacarla del código: leerla de un archivo de ajustes que no se sube (`.env`, `secrets.h` en `.gitignore`) o de la configuración de la app.
3. Cuando ya está cambiada, copiar su "huella" (columna del resumen) en un archivo `.gitleaksignore` en la raíz del repo, una por línea. Así el aviso viejo deja de salir y solo avisa de los nuevos.

**Trivy (librería con fallo):**
1. Subir la librería a la versión de la columna "Arreglo" y probar la app.
2. Si no se puede todavía, anotar el código del fallo (por ejemplo `CVE-2025-12345`) en `.github/seguridad/trivyignore` con un comentario de por qué y hasta cuándo.

## Ajustes (sin tocar el flujo)

Todo se cambia en `.github/seguridad/ajustes.env`:

| Ajuste | Valor actual | Qué hace |
|---|---|---|
| `GITLEAKS_BLOQUEA` | `si` | Pone el check en rojo si hay una contraseña. |
| `TRIVY_GRAVEDAD` | `CRITICAL,HIGH,MEDIUM` | Qué fallos se muestran. |
| `TRIVY_BLOQUEA_GRAVEDAD` | `CRITICAL` | Qué fallos ponen el check en rojo (vacío = solo avisa). |
| `TRIVY_SOLO_CON_ARREGLO` | `si` | Solo fallos que ya tienen versión arreglada. |
| `TRIVY_ESCANEOS` | `vuln,misconfig` | Librerías y configuración. |
| `MOSTRAR_UBICACION` | `si` (`no` en repos públicos) | Si el resumen dice archivo y línea. |

## Seguridad del propio escáner

- Versiones fijas: gitleaks 8.30.1 y Trivy 0.76.2 (`versiones.env`). Antes de usarlas se comprueba su huella SHA-256 contra la publicada por el proyecto; si alguien cambiara el archivo, la revisión se para.
- Las acciones de GitHub van fijadas por commit, no por etiqueta.
- Permiso mínimo: solo lectura del repo (`contents: read`), sin guardar credenciales en el disco.
- Trivy no usa su buscador de secretos: de eso se encarga gitleaks, para no repetir avisos.

## Límite que hay que saber

En firmware de Arduino/ESP32, Trivy no ve las librerías de Arduino (no tienen lista de dependencias que leer). Ahí lo que más ayuda es gitleaks: contraseñas de wifi, claves de servidor y tokens dentro del `.ino`.

## Reglas propias y falsas alarmas

- `.gitleaks.toml` (raíz): usa todas las reglas de fábrica de gitleaks y suma dos propias: **contraseña de WiFi escrita en el firmware** y **contraseña dentro de una cadena de conexión a base de datos** (web.config, .env…). Las de fábrica no detectan bien esos dos casos.
- `.gitleaksignore` (raíz, si existe): huellas de falsas alarmas revisadas el 20-dic-2026 (textos de ejemplo, datos de prueba, claves públicas por diseño, código de terceros). Si se añade una, poner encima un comentario con el porqué.
