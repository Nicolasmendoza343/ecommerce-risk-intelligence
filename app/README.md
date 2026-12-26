# app

La app de Streamlit del proyecto. Es lo que ve cualquier persona que abra el enlace: primero un
dashboard con lo que encontramos en los datos y, más adelante, páginas para probar los modelos y ver
cómo les fue.

Por ahora solo está `app.py` con una portada. Lo primero que se construye es el dashboard de inicio.

## Cómo se publica

La app vive en Streamlit Community Cloud, conectada a la rama `main` de este repositorio con
`app/app.py` como archivo principal. El enlace es permanente y es el que va en el póster.

Cualquiera del equipo puede cambiarla: hace sus cambios en una rama, abre un pull request y, cuando
se fusiona a `main`, Streamlit vuelve a publicar la app sola en el mismo enlace. No hay que correr
nada a mano.

En la versión gratis, si nadie entra en un buen rato la app se duerme, y la primera visita tarda un
poco en despertarla. Antes de presentarla conviene abrirla una vez.

## De dónde saca los datos

La app va a leer la tabla gold `tablero_pedidos` directo de BigQuery, con una cuenta de servicio de
solo lectura. La llave de esa cuenta va en los Secrets de Streamlit Cloud, nunca en el código, y la
consulta se guarda en caché para no repetirla en cada visita.

En esta carpeta no hay ni debe haber archivos de datos.

## Probar mientras se construye

Se puede correr desde Colab con ngrok, como se vio en clase. Ese enlace muere cuando se apaga Colab,
así que sirve solo para pruebas.
