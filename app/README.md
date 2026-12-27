# app

La app de Streamlit del proyecto. Es lo que ve cualquier persona que abra el enlace:
https://ecommerce-risk-intelligence-platform-obl.streamlit.app

## Dónde encaja

```
gold.tablero_pedidos ──▶ dashboard de inicio
models/*.joblib ───────▶ prioridad de un pedido, en vivo
models/evaluacion.json ▶ impacto, modelos y métricas
```

Es el final de la cadena: aquí se ve lo que salió de los datos y de los modelos.

## La idea

Un modelo que solo vive en un notebook no le sirve a nadie más. La app pone el resultado frente a la
persona que lo va a usar, el equipo de logística: cuántos pedidos llegan tarde, cuánto mejora el
trabajo con el modelo y qué prioridad tiene un pedido.

## Qué va a tener

1. **Inicio**: el dashboard, con filtros por mes, estado y categoría, tarjetas con los números
   principales, un mapa de Brasil por estado y gráficas por mes.
2. **Impacto**: cuántos retrasos encuentra el equipo revisando con el modelo frente a revisar al
   azar, cómo se reparten pedidos y retrasos entre las prioridades, y un pedido de ejemplo de la
   compra a la entrega.
3. **Prioridad**: el formulario de un pedido, al comprar o al despachar, y la prioridad que le dan
   los tres modelos.
4. **Modelos**: cómo les fue con la prueba, qué columnas suben el riesgo y dónde caen los retrasos.
5. **Métricas**: la tabla de los seis modelos y sus gráficas.

Hoy `app.py` es una página de prueba con cuatro revisiones: modelos, evaluación, BigQuery y una
predicción de ejemplo.

## conexion.py

| Función | Qué hace |
| --- | --- |
| `leer_gold(tabla)` | Trae una tabla de gold como DataFrame, guardada en caché una hora |
| `cargar_evaluacion()` | Lee `models/evaluacion.json` |
| `cargar_modelo(momento, modelo)` | Abre uno de los seis modelos |
| `opciones(momento)` | Las listas de cada selectbox y el valor típico de cada número |
| `prioridad(momento, modelo, datos)` | `"alta"`, `"media"` o `"baja"` para un pedido |

## Cómo se publica

La app vive en Streamlit Community Cloud, conectada a la rama `main` de este repositorio con
`app/app.py` como archivo principal y Python 3.11. El enlace es permanente y es el que va en el
póster.

Cualquiera del equipo puede cambiarla: hace sus cambios en una rama y abre un pull request. Ahí corre
el workflow `app`, que ejecuta `test_app.py`: carga los seis modelos, le pide una prioridad a cada
uno, revisa `evaluacion.json`, lee `gold.tablero_pedidos` y corre `app.py` sin servidor. Cuando el
cambio se fusiona a `main`, Streamlit vuelve a publicar la app sola en el mismo enlace.

En la versión gratis, si nadie entra en un buen rato la app se duerme, y la primera visita tarda un
poco en despertarla. Antes de presentarla conviene abrirla una vez.

## De dónde saca los datos

La app lee la tabla gold `tablero_pedidos` directo de BigQuery, con una cuenta de servicio de solo
lectura. La llave de esa cuenta va en los Secrets de Streamlit Cloud como `gcp_json`, nunca en el
código. Sin esa llave, `conexion.py` entra con las credenciales del entorno, que es como corre la
prueba en GitHub Actions.

En esta carpeta no hay ni debe haber archivos de datos.

## Correrla en el PC

```
pip install -r app/requirements.txt
streamlit run app/app.py
python app/test_app.py
```

Para leer BigQuery hace falta la llave en `.streamlit/secrets.toml`, en la raíz del repo, o una
cuenta con `gcloud auth application-default login`. Git ignora ese archivo.
