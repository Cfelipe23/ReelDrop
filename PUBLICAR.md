# Publicar la primera versión

Esta carpeta es el repositorio. El directorio dist está excluido de Git. Antes de hacer público el código, decide qué licencia quieres otorgar y revisa los avisos de distribución de los componentes incluidos. No se ha elegido una licencia para el código propio.

1. Crea un repositorio vacío en GitHub, sin README inicial. Autentícate en Git y sustituye USUARIO y REPOSITORIO en los comandos siguientes. Ejecútalos desde esta carpeta.

~~~powershell
git remote add origin https://github.com/USUARIO/REPOSITORIO.git
git push -u origin main
git push origin v1.0.0
~~~

2. En Actions comprueba que Windows termine correctamente. La etiqueta genera un borrador en Releases con el paquete de Rust y la suma SHA-256. La ejecución manual solo produce un artefacto.
3. Descarga el ZIP del borrador y verifica el hash con Get-FileHash .\Reels-Windows-x64.zip -Algorithm SHA256. Compara el resultado con el archivo .sha256 del mismo borrador. Prueba un Reel público autorizado en Windows antes de pulsar Publish release.

Si prefieres publicar el paquete local, crea un borrador manual con RELEASE.md y los dos archivos de dist. Ese paquete usa el motor Python. No mezcles los hashes de ambas compilaciones.

Para las siguientes versiones actualiza Cargo.toml, Cargo.lock, LEEME.txt y RELEASE.md, confirma los cambios y sube una etiqueta nueva.
