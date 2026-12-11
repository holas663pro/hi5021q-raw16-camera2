# Distribucion y archivos propietarios

Este repositorio publico documenta el analisis, pero **no distribuye**:

- el ZIP del modulo Magisk;
- `libmtkcam_metastore.so` parcheado u original;
- dumps del vendor, firmware, desensamblados extensos o logs privados;
- capturas DNG u otros datos personales del telefono.

La biblioteca modificada procede del software vendor de Tecno/MediaTek. Para
evitar redistribuir material propietario, cada persona que quiera estudiar el
caso debe extraer los archivos de su propio dispositivo y revisar las licencias
aplicables. La presencia de una descripcion tecnica aqui no concede derechos
sobre esos binarios.

El repositorio incluye `tools/build_module.py`, que aplica el parche solo a una
copia local cuyo SHA-256 coincide con el binario probado. El script genera el
ELF parcheado y el ZIP en una carpeta local ignorada por Git; no descarga ni
incluye el archivo vendor.

Antes de publicar logs o capturas, elimina identificadores, rutas personales,
datos de red y cualquier otro dato privado.
