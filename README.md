# Riesgo de retraso en pedidos de e-commerce

Este proyecto intenta responder una pregunta sencilla: cuando alguien compra en una tienda en línea,
¿podemos saber en ese mismo momento si su pedido va a llegar tarde?

Trabajamos con los datos públicos de Olist, una tienda en línea de Brasil, con cerca de 99 mil
pedidos entre 2016 y 2018. Es el proyecto del curso de Aprendizaje Automático de la CUN.

## Por qué importa

Casi 7 de cada 100 pedidos entregados llegan después del día que se le prometió al cliente. Si la
tienda lo supiera al momento de la compra, podría avisarle al cliente, prometer un plazo más
realista o vigilar ese envío de cerca.

El modelo aprende solo de lo que se conoce cuando se hace la compra: qué se compró, cuánto pesa,
desde dónde sale, hacia dónde va, qué plazo se prometió y cómo se pagó. Las fechas de despacho y de
entrega no entran, porque ese día todavía no existen.

## Cómo está armado

![Arquitectura del proyecto](docs/arquitectura.png)

1. GitHub Actions baja los 9 CSV de Olist desde Kaggle y los carga en BigQuery tal como llegan. Esa
   es la capa raw.
2. Con SQL los pasamos a tablas con sus tipos y nombres correctos (silver) y armamos la tabla del
   dashboard (gold).
3. El notebook lee silver, explora los datos, arma la tabla del modelo y entrena tres modelos: una
   regresión logística, XGBoost y una red neuronal.
4. Una app de Streamlit muestra el dashboard y, más adelante, deja probar los modelos con un pedido
   nuevo.

Los datos no se guardan en este repositorio. Viven en BigQuery, y el pipeline los vuelve a construir
cuando hace falta.

## Qué hay en cada carpeta

| Carpeta | Qué tiene |
|---|---|
| `app/` | La app de Streamlit |
| `notebooks/` | El notebook con el análisis y los modelos |
| `sql/` | Las consultas que crean las tablas silver y gold |
| `src/` | Los scripts que cargan los datos y corren el SQL |
| `ci/` | La revisión que hace el pipeline al final |
| `infra/` | Terraform para los datasets de BigQuery |
| `.github/workflows/` | Los dos pipelines de GitHub Actions |
| `docs/` | Los diagramas del proyecto |

Cada carpeta tiene su propio README con más detalle.

## Cómo se trabaja

Nada se crea a mano en la nube. Todo cambio entra por un pull request, y ahí el pipeline solo
revisa. Cuando el cambio se fusiona a `main`, el pipeline hace el trabajo de verdad: carga,
transforma y verifica. La app sigue la misma idea: está conectada a `main` en Streamlit Community
Cloud, y cada merge la vuelve a publicar en el mismo enlace.

## En qué va

- Pipeline de datos con raw, silver y gold: listo.
- Análisis exploratorio y tabla del modelo: listos.
- Entrenamiento y evaluación de los modelos: en curso.
- App: en construcción.

## Datos

Olist. (2018). *Brazilian E-Commerce Public Dataset by Olist* [Conjunto de datos]. Kaggle.
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Licencia CC BY-NC-SA 4.0.
