# Alcance y comprobaciones

Este constructor crea el modulo en tu PC; no descarga ni distribuye archivos
vendor. Solo acepta el ELF exacto que se probo para este caso. Si tu hash no
coincide, el script se detiene en vez de intentar aplicar offsets a ciegas.

## Construir el modulo localmente

1. Desactiva cualquier version anterior de este modulo en Magisk y reinicia.
   Asi evitas copiar por error la biblioteca parcheada que el modulo monta.
2. Extrae la biblioteca del mismo firmware que vas a probar. Con root y ADB,
   puedes copiarla al PC asi:

   ```sh
   adb exec-out su -c 'cat /vendor/lib64/libmtkcam_metastore.so' \
     > ./libmtkcam_metastore.so
   ```

   Conserva una copia intacta. Si extraerla del telefono no funciona, usa una
   copia de tu propio dump o firmware correspondiente; no uses la biblioteca
   parcheada del modulo anterior.

3. Usa Python 3; no requiere paquetes adicionales. Desde la raiz del repo:

   ```sh
   python3 tools/build_module.py \
     --input ./libmtkcam_metastore.so \
     --output-dir ./build
   ```

4. Si el binario es exactamente el usado en este caso, el constructor crea:

   - `build/hi5021q_raw16_4096x3072_magisk_module.zip`
   - `build/libmtkcam_metastore_raw16_4096x3072.so`
   - `build/module/`, el arbol del modulo antes de empaquetar

El constructor comprueba el SHA-256 del original, la arquitectura ELF AArch64,
las instrucciones esperadas y el espacio disponible para los stubs. Rechaza
binarios diferentes. El hash esperado para este caso es
`cbff34e1dfaf7c4e605d608a1aa7940126b2da64b56f93bc00f316b3beb691a7`. No subas
el ELF generado ni el ZIP a este repositorio: incluyen una biblioteca vendor
propietaria.

Instala el ZIP local desde Magisk y reinicia. Si la camara falla, desactiva el
modulo en Magisk y reinicia.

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
