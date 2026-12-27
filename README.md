# PrevIA · Riesgo de retraso en pedidos de e-commerce

[![app](https://github.com/Nicolasmendoza343/ecommerce-risk-intelligence/actions/workflows/app.yml/badge.svg)](https://github.com/Nicolasmendoza343/ecommerce-risk-intelligence/actions/workflows/app.yml)
[![pipeline](https://github.com/Nicolasmendoza343/ecommerce-risk-intelligence/actions/workflows/pipeline.yml/badge.svg)](https://github.com/Nicolasmendoza343/ecommerce-risk-intelligence/actions/workflows/pipeline.yml)
[![terraform](https://github.com/Nicolasmendoza343/ecommerce-risk-intelligence/actions/workflows/terraform.yml/badge.svg)](https://github.com/Nicolasmendoza343/ecommerce-risk-intelligence/actions/workflows/terraform.yml)

Casi 7 de cada 100 pedidos de un marketplace llegan después de la fecha prometida, y revisarlos todos
no es posible. PrevIA ordena los pedidos según su riesgo de llegar tarde y les da una prioridad alta,
media o baja, para que el equipo de logística sepa cuáles mirar primero.

El proyecto cubre el recorrido completo, desde la carga de los datos en BigQuery hasta una app
publicada, con la infraestructura en código y el despliegue automatizado.

**[Abrir la app](https://ecommerce-risk-intelligence-platform-obl.streamlit.app)** ·
**[Ver el notebook](notebooks/riesgo_retraso_pedidos.ipynb)** ·
**[Ficha de los modelos](models/README.md)**

## Resultados

Los modelos se entrenaron con 77.866 pedidos, comprados hasta mayo de 2018, y se probaron con 18.603
de junio a agosto que no habían visto. El modelo recomendado es la regresión logística, y predice en
dos momentos del pedido:

| Con la prueba | El día de la compra | En el despacho |
| --- | --- | --- |
| Retrasos encontrados al revisar el 20 % de los pedidos (al azar serían 20 de cada 100) | 34 de cada 100 | **68 de cada 100** |
| ROC-AUC | 0,695 | **0,830** |
| AUC-PR (al azar sería 0,036) | 0,073 | **0,247** |

El modelo mejora en el despacho porque ya se sabe cuánto tardó el vendedor en entregar el pedido a la
transportadora. También comparamos XGBoost y una red neuronal, que en la validación quedaron a menos
de 0,01 de AUC-PR de la logística, por lo que elegimos la más fácil de explicar. En la prueba del
despacho XGBoost ordenó mejor los pedidos, con un AUC-PR de 0,502, y es el candidato para la siguiente
versión.

## Mapa del repositorio

**Según lo que quieras ver:**

| Si te interesa | Empieza por |
| --- | --- |
| El producto terminado | [La app publicada](https://ecommerce-risk-intelligence-platform-obl.streamlit.app) y su [código](app/README.md) |
| El análisis y el modelado | [El notebook](notebooks/riesgo_retraso_pedidos.ipynb), con sus salidas guardadas |
| Qué tan bien funcionan los modelos y sus límites | [La ficha de los modelos](models/README.md) |
| Cómo se construyen los datos | [Las consultas SQL](sql/README.md) y [la carga desde Kaggle](src/README.md) |
| La automatización y la nube | [Los workflows](.github/workflows/README.md) y [Terraform](infra/README.md) |

**Carpeta por carpeta**, en el orden en que avanzan los datos:

| Carpeta | Qué hace |
| --- | --- |
| [`infra/`](infra/README.md) | Crea en Google Cloud los tres datasets de BigQuery y la cuenta de solo lectura de la app, con Terraform |
| [`src/`](src/README.md) | Baja los 9 CSV de Kaggle, los carga en raw y ejecuta los SQL |
| [`sql/`](sql/README.md) | Construye las 7 tablas de silver y la tabla gold que lee la app |
| [`ci/`](ci/README.md) | Revisa que cada tabla exista, tenga filas y esté documentada |
| [`notebooks/`](notebooks/README.md) | Explora los datos, entrena los modelos y los evalúa |
| [`models/`](models/README.md) | Guarda los seis modelos entrenados y sus resultados |
| [`app/`](app/README.md) | Muestra los datos y deja probar los modelos, con Streamlit |
| [`docs/`](docs/README.md) | Tiene los diagramas, en imagen y en formato editable |
| [`.github/workflows/`](.github/workflows/README.md) | Corre las revisiones y los despliegues con GitHub Actions |

## Arquitectura

![Arquitectura del proyecto](docs/arquitectura.png)

Los datos pasan por tres capas en BigQuery: raw los guarda como llegan, silver les pone tipos y
nombres, y gold deja la tabla que lee la app. El notebook lee silver, entrena los modelos y los guarda
en `models/`, y de ahí los abre la app para darle la prioridad a cada pedido.

## Decisiones técnicas

- **Entrenamiento y prueba separados por fecha.** El modelo siempre va a predecir pedidos posteriores
  a los que vio, así que se evalúa de la misma forma, y los hiperparámetros se eligen con cuatro
  cortes por fecha dentro del entrenamiento.
- **Solo datos que se conocen al predecir.** La fecha de entrega nunca entra como variable, y los
  datos del despacho solo los usa el modelo que predice en ese momento.
- **AUC-PR en vez de exactitud.** Decir que ningún pedido llega tarde acierta el 96 % de las veces y
  no encuentra ni un retraso.
- **La preparación va dentro del modelo guardado.** Rellenar vacíos, escalar y codificar son parte del
  mismo `Pipeline`, por lo que la app prepara los datos igual que en el entrenamiento.
- **Sin llaves de Google en GitHub.** Los workflows entran a Google Cloud con Workload Identity
  Federation, y la cuenta de la app solo puede leer gold.
- **Todo cambio pasa por un pull request.** Ahí se validan los SQL, el plan de Terraform y la app, y
  al fusionar a `main` se aplican los cambios.

## Tecnologías

| Parte | Herramientas |
| --- | --- |
| Datos | BigQuery, SQL, Python, pandas |
| Modelos | scikit-learn, XGBoost |
| App | Streamlit, Plotly |
| Infraestructura y automatización | Terraform, GitHub Actions, Workload Identity Federation |

## Cómo correrlo

La forma más rápida de verlo es abrir la app publicada. Para correrla en un PC, con Python 3.10 o 3.11:

```bash
git clone https://github.com/Nicolasmendoza343/ecommerce-risk-intelligence.git
cd ecommerce-risk-intelligence
pip install -r app/requirements.txt
streamlit run app/app.py
```

La página de Inicio y las distancias típicas necesitan acceso de lectura a BigQuery, como explica
[`app/README.md`](app/README.md). Los modelos ya están en el repositorio y no hay que entrenarlos. Para
correr el notebook, los pasos están en [`notebooks/README.md`](notebooks/README.md).

## Limitaciones

- De cada 100 pedidos en prioridad alta solo 13 llegan tarde en el despacho, por lo que la prioridad
  ordena el riesgo y no asegura que un pedido se vaya a retrasar.
- Los datos llegan hasta 2018 y los retrasos cambian mucho de un mes a otro, así que habría que
  entrenar de nuevo con datos recientes antes de usarlo en una operación real.

## Equipo

Laura Sarmiento Solarte, Jose Gonzales Flores, Fredy Caballero Quintero, Jeisson Cordoba Marin y Sadi
Mendoza Soriano. Proyecto de la Especialización en Inteligencia Artificial de la CUN.

## Datos

Olist. (2018). *Brazilian E-Commerce Public Dataset by Olist* (Versión 7) [Conjunto de datos]. Kaggle.
https://doi.org/10.34740/kaggle/dsv/195341. Licencia CC BY-NC-SA 4.0. Los datos no se guardan en este
repositorio.
