# Alcance y comprobaciones

Esta documentacion describe un caso experimental, no un instalador. No flashees
una biblioteca obtenida de otro modelo ni asumas que los offsets son validos
para una version distinta.

## Antes de investigar

1. Identifica el modelo, ROM, sensor y version exacta de
   `libmtkcam_metastore.so`.
2. Conserva una copia intacta de los archivos extraidos de tu propio telefono.
3. Registra el hash SHA-256 del binario original y compara sus metadatos con
   los del dispositivo de este informe.
4. Asegura un metodo de desactivar el modulo Magisk y volver al arranque
   anterior.

## Verificacion Camera2

En el telefono, inspecciona la camara con `dumpsys media.camera`. Para considerar
que los metadatos RAW estan expuestos, comprueba tanto:

- La capacidad `RAW` en `android.request.availableCapabilities`.
- Una salida RAW16 (`format 32`) de `4096 x 3072` en
  `android.scaler.availableStreamConfigurations`.
- Entradas del mismo tamano para las duraciones minimas y de espera.

Esto solo comprueba los metadatos. La prueba funcional requiere una aplicacion
Camera2 que solicite realmente el stream RAW y que confirme la entrega del
buffer/archivo de salida.

## Durante la prueba

- Empieza con una sola captura y conserva los logs desde antes de abrir la
  camara hasta despues del resultado.
- Si aparecen bloqueos del ISP, errores `DEAD_OBJECT` o la camara deja de
  funcionar, desactiva el modulo en Magisk y reinicia.
- No atribuyas el exito a una aplicacion concreta si la solicitud RAW se hizo
  desde otra app.
