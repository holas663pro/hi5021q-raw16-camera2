# RAW de verdad en el HI5021Q

## Camera2 RAW16 en el Tecno Spark 10 KI5q

Investigacion experimental para exponer y probar captura RAW16 en la camara
principal HI5021Q del Tecno Spark 10 KI5q. El trabajo combino inspeccion de
metadatos Camera2, analisis de bibliotecas MediaTek, un overlay systemless de
Magisk y pruebas reales en el telefono.

> **Resultado reportado:** Fabian logro obtener RAW tras ajustar el stream a
> 4096x3072, el tamano que informa el sensor. Este resultado corresponde a su
> dispositivo y software; no implica compatibilidad universal.

## El dispositivo probado

| Componente | Dato |
| --- | --- |
| Telefono | Tecno Spark 10 KI5q |
| SoC | MediaTek Helio G37 / MT6765 |
| Sensor principal | HI5021Q_MIPI_RAW |
| Matriz activa y de pixeles | 4096x3072 |
| Filtro de color | GRBG |
| White level | 1023 |
| Software probado | crDroid 10.13 GSI, Magisk |

## Que encontramos

- Camera2 inicialmente no anunciaba la capacidad RAW para la camara trasera.
- El pipeline MediaTek incluia componentes para RAW16, pero anunciar la
  capacidad no bastaba para completar una captura.
- La primera configuracion experimental publico RAW16 a 2560x1920. El HAL
  acepto configurar el stream, pero la captura produjo timeouts del ISP.
- `dumpsys media.camera` reporto que el sensor tiene una matriz de 4096x3072.
  La tabla RAW16 se ajusto a ese tamano en las configuraciones de stream,
  duraciones minimas y duraciones de espera.
- Fabian informo que despues de ese ajuste logro RAW.

La explicacion tecnica y los limites estan en
[`docs/HALLAZGO.md`](docs/HALLAZGO.md).

## Contenido

- [`docs/HALLAZGO.md`](docs/HALLAZGO.md): observaciones, cambios y resultado.
- [`docs/REPRODUCCION.md`](docs/REPRODUCCION.md): alcance y comprobaciones para
  repetir la investigacion de forma segura.
- [`docs/DISTRIBUCION.md`](docs/DISTRIBUCION.md): por que este repositorio no
  contiene el modulo ni la biblioteca vendor.

## Importante

Este repositorio es una **documentacion del caso**, no un paquete flasheable.
No incluye el ZIP de Magisk, el ELF parcheado, bibliotecas originales, dumps
completos ni logs privados. `libmtkcam_metastore.so` es software propietario
de la plataforma; cada persona debe obtener los archivos de su propio
dispositivo y respetar sus licencias.

El cambio es experimental y especifico del binario/firmware analizado. Una
biblioteca distinta, otro sensor o una version diferente de ROM pueden
comportarse de otra manera. Mantener disponible el metodo de desactivar el
modulo y volver al estado anterior antes de probar modificaciones.

## Creditos

- **Fabian:** dispositivo, investigacion y pruebas.
- **Copilot y Gemini:** asistencia tecnica durante el analisis y la
  documentacion.
