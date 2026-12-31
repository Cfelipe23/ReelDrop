# Descargar Reels

Aplicación portátil en español para guardar Reels públicos de Instagram en Windows 10 y 11 de 64 bits. Permite procesar una lista y guardar aparte los enlaces de publicaciones.

## Descarga e inicio

1. En **Releases**, abre la versión más reciente y descarga **Reels-Windows-x64.zip** en **Assets**. El ZIP marcado «Source code» contiene solo el código.
2. Haz clic derecho en el ZIP y selecciona **Extraer todo**. Elige una carpeta donde puedas escribir.
3. Abre **Descargar Reels.exe** dentro de la carpeta extraída. Incluye Python y yt-dlp. Mantén juntos los archivos.
4. Pega un enlace o pulsa **Abrir TXT** y después **Iniciar**.

## Ejemplo de lista

Guarda el texto en UTF-8. Sustituye los códigos del ejemplo por enlaces reales.

~~~text
[https://www.instagram.com/reel/ABC/][https://www.instagram.com/reel/DEF/],
[https://www.instagram.com/p/XYZ/]
~~~

Si usas corchetes, solo se lee su contenido. También puedes pegar enlaces simples separados por saltos de línea. **Usar lista.txt** abre el archivo junto al programa.

- **Abrir videos** muestra la subcarpeta Reels. Se conservan los archivos existentes.
- **Ver posts** abre posts.txt. Los enlaces /p/ se registran tal como se reciben, incluidos sus parámetros. No compartas este archivo si contiene información privada.
- **Detener** espera a que termine el enlace actual. **Ver errores** permite copiar los enlaces fallidos.
- Para actualizar, extrae la nueva versión en otra carpeta y conserva tus videos y listas.

Usa solo contenido que tengas permiso de descargar. La aplicación se conecta a Instagram. Las cuentas privadas, restricciones de acceso y cambios en Instagram pueden impedir las descargas. No se solicitan credenciales. El ejecutable no tiene firma digital.

## Desarrollo

La interfaz usa Tkinter. Cada enlace se procesa con el ejecutable Rust si está presente o con respaldo.py. Ambos usan yt-dlp. Para ejecutar desde código en Windows con Python 3.14 x64 y Tkinter:

~~~powershell
python -m pip install -r requirements.txt
python interfaz.py
~~~

Para crear el paquete completo usa una copia limpia del repositorio, Rust estable con las herramientas de compilación de C++ de Visual Studio y el compilador de .NET Framework de Windows. Usa una instalación limpia de Python, ya que se incluyen su biblioteca estándar y DLL.

~~~powershell
cargo test --locked
cargo build --release --locked
python build.py
python verify.py
~~~

El ZIP y su suma SHA-256 aparecen en dist. Sin el binario de Rust, build.py empaqueta el motor Python. Para repetir la compilación mueve la carpeta dist anterior fuera del proyecto. La verificación utiliza datos temporales y no descarga contenido real.

Consulta [PUBLICAR.md](PUBLICAR.md) para preparar una versión en GitHub.
