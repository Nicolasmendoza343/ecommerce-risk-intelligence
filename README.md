# Riesgo de retraso en pedidos de e-commerce

Este proyecto intenta responder una pregunta sencilla: cuando alguien compra en una tienda en línea,
¿podemos saber en ese mismo momento si su pedido va a llegar tarde?

Trabajamos con los datos públicos de Olist, una tienda en línea de Brasil, con cerca de 99 mil
pedidos entre 2016 y 2018. Empezó como el proyecto del curso de Aprendizaje Automático de la CUN y
lo armamos como lo haríamos en un equipo de datos de verdad.

## Por qué importa

Casi 7 de cada 100 pedidos entregados llegan después del día que se le prometió al cliente. Si la
tienda lo supiera al momento de la compra, podría avisarle al cliente, prometer un plazo más
realista o vigilar ese envío de cerca.

El modelo aprende solo de lo que se conoce cuando se hace la compra: qué se compró, cuánto pesa,
desde dónde sale, hacia dónde va, qué plazo se prometió y cómo se pagó. Una segunda versión predice
al despachar, cuando ya se sabe cuánto tardó el vendedor en entregar el paquete a la transportadora.
La fecha de entrega nunca entra, porque ese día todavía no existe.

## La arquitectura

![Arquitectura del proyecto](docs/arquitectura.png)

```
             GitHub Actions (cada merge y el día 1 de cada mes)
                     │
Kaggle ──▶ raw ──▶ silver ──▶ gold ──▶ app de Streamlit
 Olist    (texto)  (tipos)   (tabla      (dashboard y
                     │       del tablero)  predicción)
                     ▼                        ▲
                  notebook ── modelos ────────┘
              (análisis y entrenamiento)
```

Usamos la arquitectura por capas que es común en los equipos de datos. raw guarda los datos tal
como llegan, silver los deja limpios y con sus tipos, y gold tiene tablas listas para una necesidad
concreta. Así, si algo sale mal en una capa, se puede reconstruir desde la anterior sin volver a
empezar.

## Las fases y dónde vive cada una

| Fase | Qué hace | Carpeta |
|---|---|---|
| Infraestructura | Crea los tres datasets de BigQuery, uno por capa | `infra/` |
| Ingesta | Baja los 9 CSV de Kaggle y los carga en raw como texto | `src/ingestion/` |
| Transformación | Convierte raw en silver y arma gold, todo en SQL | `sql/` y `src/transform/` |
| Verificación | Revisa que cada tabla exista, tenga filas y esté documentada | `ci/` |
| Orquestación | Corre las fases anteriores en orden y sin intervención humana | `.github/workflows/` |
| Análisis y modelo | Explora los datos, arma la tabla del modelo y entrena | `notebooks/` |
| Presentación | Muestra el dashboard y deja probar los modelos | `app/` |
| Documentación | Diagramas de la arquitectura, del pipeline y del esquema | `docs/` |

Cada carpeta tiene su propio README con la idea detrás y lo que hace cada parte del código.

## Cómo se trabaja

Nada se crea a mano en la nube. Todo cambio entra por un pull request, y ahí el pipeline solo
revisa: compila el código y le pide a BigQuery que valide los SQL sin crear nada. Cuando el cambio
se fusiona a `main`, el pipeline corre solo las capas que cambiaron y las que dependen de ellas, y
al final lo verifica todo. El día 1 de cada mes vuelve a construir todas las capas en orden, porque
el sandbox de BigQuery borra las tablas a los 60 días.

La app sigue la misma idea: está conectada a `main` en Streamlit Community Cloud, y cada merge la
vuelve a publicar en el mismo enlace.

Los datos no se guardan en este repositorio. Viven en BigQuery y el pipeline los vuelve a construir
cuando hace falta.

## En qué va

- Pipeline de datos con raw, silver y gold: listo.
- Análisis exploratorio y tabla del modelo: listos.
- Entrenamiento y evaluación de los modelos: listos. Seis modelos (regresión logística, XGBoost y
  red neuronal, al comprar y al despachar) en `models/`, con sus parámetros en `models/README.md`.
- App: publicada en https://ecommerce-risk-intelligence-platform-obl.streamlit.app, con una página
  de prueba; las páginas del dashboard y de los modelos están en construcción.

## Datos

Olist. (2018). *Brazilian E-Commerce Public Dataset by Olist* [Conjunto de datos]. Kaggle.
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Licencia CC BY-NC-SA 4.0.
