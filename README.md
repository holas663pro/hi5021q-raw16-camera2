# ¡RAW en el Tecno Spark 10! Metiéndole mano al HI5021Q

## Cómo conseguimos RAW16 en el Camera2 del KI5q

El teléfono sacaba fotos normales, pero Camera2 ni se enteraba de que podía
haber RAW. Así que me puse a revisar las librerías de MediaTek, seguir los
metadatos y probar. No hubo botón secreto ni propiedad mágica: hubo desensamble,
logs, un par de intentos fallidos y bastante curiosidad. 😅

**Spoiler: en este Tecno Spark 10 KI5q sí conseguí RAW.** La pista clave fue
dejar de anunciar un stream de 2560x1920 y usar los 4096x3072 que reporta el
sensor.

> Ojo: esto se comprobó en un solo modelo y una configuración concreta. No
> significa que ya funcione en todos los teléfonos Tecno; depende del sensor,
> el HAL y el firmware.

## El equipo de esta aventura

| Componente | Dato |
| --- | --- |
| Teléfono | Tecno Spark 10 KI5q |
| SoC | MediaTek Helio G37 / MT6765 |
| Sensor principal | HI5021Q_MIPI_RAW |
| Matriz activa y de píxeles | 4096x3072 |
| Filtro de color | GRBG |
| White level | 1023 |
| Software probado | crDroid 10.13 GSI, Magisk |

## La historia, en corto

1. Camera2 no anunciaba RAW para la cámara trasera, aunque el pipeline MediaTek
   ya traía piezas relacionadas con RAW16.
2. Me puse a analizar y desensamblar `libmtkcam_metastore.so` para ver cómo se
   armaban los metadatos de la HI5021Q.
3. La primera prueba anunció RAW16 a 2560x1920. El HAL aceptó el stream, pero
   al intentar capturar aparecieron timeouts del ISP. O sea: anunciarlo no era
   suficiente.
4. `dumpsys media.camera` reportó que la matriz del sensor es 4096x3072.
   Ajusté a ese tamaño las entradas RAW16 de configuración de stream, duración
   mínima y duración de espera.
5. Con ese ajuste, por fin conseguí RAW. ¡Esa era la pieza que faltaba!

La parte técnica, por si quieres bajar a los detalles, está en
[`docs/HALLAZGO.md`](docs/HALLAZGO.md).

## Qué hay en este repo

- [`docs/HALLAZGO.md`](docs/HALLAZGO.md): qué encontré y qué cambió.
- [`docs/REPRODUCCION.md`](docs/REPRODUCCION.md): cómo revisar el resultado y
  generar tu ZIP local y hacer pruebas con cuidado.
- [`docs/DISTRIBUCION.md`](docs/DISTRIBUCION.md): por qué no subo el binario
  propietario.
- [`tools/build_module.py`](tools/build_module.py): constructor local del
  módulo, limitado al ELF exacto que se probó.

## Antes de emocionarse y flashear cosas

Este repo cuenta la historia y trae un constructor, pero **no incluye un ZIP
para instalar**. El script genera el módulo en tu PC a partir de tu copia local
de `libmtkcam_metastore.so`; no subo el ELF ni el ZIP porque contienen una
biblioteca propietaria de Tecno/MediaTek.

El constructor solo acepta el hash exacto del binario probado en este KI5q.
Otro teléfono, otro sensor o una actualización no pasan esa comprobación y
pueden necesitar un análisis distinto. Si pruebas algo parecido, guarda una
copia original y ten a mano cómo desactivar el módulo si la cámara se pone de
malas.

## Créditos

- **Fabian:** puso el teléfono, siguió la investigación y se encargó de las
  pruebas reales.
- **Copilot y Gemini:** echaron una mano con el análisis y la documentación.
