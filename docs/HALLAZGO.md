# Hallazgo tecnico

## Situacion inicial

La camara trasera aparecia como Camera2 FULL, pero sus metadatos no anunciaban
la capacidad RAW. En la biblioteca `libmtkcam_metastore.so` se encontro que el
constructor de metadatos de proyecto para `HI5021Q_MIPI_RAW` publicaba otras
capacidades sin incluir RAW (`ANDROID_REQUEST_AVAILABLE_CAPABILITIES` valor
3).

El pipeline MediaTek incluia componentes relacionados con RAW16, entre ellos
`Raw16Node` y `AppRaw16Reprocessor`. Esto indicaba que habia codigo de
procesamiento, pero no demostraba que el sensor y la configuracion especifica
pudieran completar la captura.

## El desajuste de tamano

Los metadatos observados en el telefono indicaron:

- `activeArraySize`: 4096x3072.
- `pixelArraySize`: 4096x3072.
- `colorFilterArrangement`: GRBG.
- `whiteLevel`: 1023.

La primera variante experimental anuncio un stream RAW16 (`format 0x20`,
`HAL_PIXEL_FORMAT_RAW16`) de 2560x1920. Android acepto configurarlo, pero el
intento de captura mostro timeouts `ISP_WaitIrq`; en el analisis del pipeline
tambien aparecio un mensaje de que no encontraba una pareja compatible entre
sensor y tamano RAW16.

## Ajuste y resultado

Se preparo una segunda variante experimental, limitada al constructor de
metadatos del HI5021Q. Anuncia RAW y usa 4096x3072 para las tuplas RAW16 de:

- `ANDROID_SCALER_AVAILABLE_STREAM_CONFIGURATIONS` (`0xd000a`).
- `ANDROID_SCALER_AVAILABLE_MIN_FRAME_DURATIONS` (`0xd000b`).
- `ANDROID_SCALER_AVAILABLE_STALL_DURATIONS` (`0xd000c`).

Las duraciones numericas no se cambiaron; se ajustaron las dimensiones de las
entradas RAW16 correspondientes. El modulo monta la biblioteca de forma
systemless en `system/vendor/lib64/libmtkcam_metastore.so`.

Despues de probar la variante 4096x3072, Fabian reporto que consiguio RAW. El
repositorio conserva ese resultado como reporte del usuario; no incluye la
imagen de prueba ni afirma validacion en otros telefonos.

## Limites de la evidencia

- `dumpsys` confirma lo que el HAL anuncia, no por si solo que entregue un
  buffer RAW.
- La configuracion exitosa del stream tampoco bastaba: la primera variante
  con 2560x1920 termino en timeouts del ISP.
- La comprobacion final de captura corresponde al reporte de Fabian en su
  Tecno Spark 10 KI5q, con el software indicado en el README.
- No se ha establecido que el parche sirva con otras versiones del HAL,
  sensores o ROM.
