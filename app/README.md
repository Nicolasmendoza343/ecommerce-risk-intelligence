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

## Qué tiene

1. **Inicio**: el negocio, el problema y lo que resolvemos; el resultado en la prueba, al comprar o
   al despachar; y el dashboard, con filtros por mes, estado y categoría, tarjetas con los números
   principales, el mapa de Brasil por estado y gráficas por estado, mes, distancia, categoría y plazo,
   cada una con una frase que dice lo que muestra.
2. **Impacto**: cuántos retrasos encuentra el equipo revisando con cada modelo frente a revisar al
   azar, cómo se reparten pedidos y retrasos entre las prioridades, y un pedido de ejemplo de la
   compra a la entrega.
3. **Regresión logística, XGBoost y Red neuronal**: qué es cada modelo y tres vistas. «Llenar el
   pedido» es el formulario, al comprar o al despachar, con la prioridad que da el modelo y lo que
   dicen los otros dos; «Ver la gráfica» muestra cómo cambia el puntaje con el plazo, con
   deslizadores de distancia, plazo y día de entrega; «Cómo le fue» muestra cuántos retrasos
   encuentra según cuántos pedidos se revisen.
4. **Comparación**: las tarjetas por modelo, la tabla de métricas con su glosario, las métricas
   principales, la curva de retrasos encontrados y los datos que más suben el riesgo.
5. **Arquitectura**: los diagramas de `docs/`.

Las páginas están en `paginas/`. Lo que comparten las páginas de modelo (el momento, el formulario,
la gráfica y la prioridad) está en `formulario.py`, y las listas de nombres y los colores, en
`datos.py`. Todo usa componentes de Streamlit, sin HTML ni CSS propios; el tema está en
`.streamlit/config.toml`.

## conexion.py

| Función | Qué hace |
| --- | --- |
| `leer_gold(tabla)` | Trae una tabla de gold como DataFrame, guardada en caché una hora |
| `cargar_evaluacion()` | Lee `models/evaluacion.json` |
| `cargar_modelo(momento, modelo)` | Abre uno de los seis modelos |
| `opciones(momento)` | Las listas de cada selectbox y el valor típico de cada número |
| `puntajes(momento, modelo, pedidos)` | El puntaje de 0 a 1 de cada pedido de una lista |
| `nivel(momento, modelo, puntaje)` | `"alta"`, `"media"` o `"baja"` según los límites del modelo |
| `prioridad(momento, modelo, datos)` | `"alta"`, `"media"` o `"baja"` para un pedido |

## Cómo se publica

La app vive en Streamlit Community Cloud, conectada a la rama `main` de este repositorio con
`app/app.py` como archivo principal y Python 3.11. El enlace es permanente y es el que va en el
póster.

Cualquiera del equipo puede cambiarla: hace sus cambios en una rama y abre un pull request. Ahí corre
el workflow `app`, que ejecuta `test_app.py`: carga los seis modelos, le pide una prioridad a cada
uno, revisa `evaluacion.json`, lee `gold.tablero_pedidos` y abre cada página sin servidor, en los dos
momentos, con las tres vistas de los modelos y el formulario enviado. Cuando el cambio se fusiona a
`main`, Streamlit vuelve a publicar la app sola en el mismo enlace.

En la versión gratis, si nadie entra en un buen rato la app se duerme, y la primera visita tarda un
poco en despertarla. Antes de presentarla conviene abrirla una vez.

## De dónde saca los datos

La app lee la tabla gold `tablero_pedidos` directo de BigQuery, con una cuenta de servicio de solo
lectura, y guarda los pedidos en caché 24 horas para no repetir la consulta en cada visita. La llave de
esa cuenta va en los Secrets de Streamlit Cloud como `gcp_json`, nunca en el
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
