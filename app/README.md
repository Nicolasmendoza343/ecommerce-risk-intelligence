# app

La app de Streamlit del proyecto. Es lo que ve cualquier persona que abra el enlace.

## Dónde encaja

```
gold.tablero_pedidos ──▶ dashboard de inicio
modelos del notebook ──▶ página de predicción
```

Es el final de la cadena: aquí se ve lo que salió de los datos y de los modelos.

## La idea

Un modelo que solo vive en un notebook no le sirve a nadie más. La app pone el resultado frente a la
persona que lo va a usar: primero, un dashboard con cuántos pedidos llegan tarde, dónde y cuándo;
después, un formulario donde uno inventa un pedido y los modelos dicen si va a llegar tarde.

## Qué va a tener

1. **Inicio**: el dashboard, con filtros por mes, estado y categoría, tarjetas con los números
   principales, un mapa de Brasil por estado y gráficas por mes, distancia y categoría. Es lo primero
   que se construye.
2. **Predicción**: el formulario de un pedido nuevo y la respuesta de los tres modelos.
3. **Evaluación**: cómo le fue a cada modelo, con sus métricas y su matriz de confusión.

Por ahora solo está `app.py` con una portada.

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
