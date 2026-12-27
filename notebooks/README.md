# notebooks

Aquí está `riesgo_retraso_pedidos.ipynb`, el notebook donde se hace el trabajo de machine learning.
Cuenta el proyecto de principio a fin, así que es el mejor lugar para empezar si quieres entender qué
hicimos y por qué lo decidimos así.

## Dónde encaja

```
silver ──▶ notebook ──▶ models/ (seis modelos y evaluacion.json) ──▶ app
```

Lee las tablas silver de BigQuery, y de aquí salen los modelos que usa la app.

## La idea

Seguimos el orden de un proyecto de ciencia de datos: entender el problema, entender los datos,
prepararlos, modelar y evaluar. Cada paso queda escrito al lado de su código, con la razón de cada
decisión, para que alguien que no estuvo pueda seguir el razonamiento.

La tabla del modelo se arma aquí y no en gold, porque solo puede llevar lo que se conoce al momento de
la compra. La limpieza que aprende de los datos (completar vacíos, escalar y codificar) va dentro del
modelo y se ajusta solo con los pedidos de entrenamiento, para que el modelo no vea los de prueba.

## Qué hace cada sección

1. **El problema empresarial**: qué queremos predecir y por qué le sirve a la tienda.
2. **Contexto y pipeline**: de dónde vienen los datos y cómo llegan a BigQuery.
3. **Esquema**: las tablas de silver y cómo se relacionan.
4. **Importación**: trae cada tabla silver a un DataFrame de pandas.
5. **Análisis exploratorio**: revisa cada tabla por separado (vacíos, rangos y distribuciones) y
   define qué es llegar tarde: al menos un día después del día prometido.
6. **Limpieza y tabla final**: arma la tabla de pedidos con la etiqueta y 16 variables, y mira cómo
   se relacionan las numéricas entre sí y con el retraso.
7. **Modelado**: separa entrenamiento y prueba por fecha, prepara las columnas, decide si entra el
   mes de compra y busca los hiperparámetros de la regresión logística, XGBoost y la red neuronal
   con cuatro cortes por fecha, incluida la curva de épocas de la red.
8. **Evaluación**: mide los tres modelos con la prueba: la curva de retrasos encontrados, el umbral
   de decisión, las métricas, las matrices de confusión y los pesos de la regresión logística.
9. **Predecir al despachar**: repite todo con cuatro columnas que se conocen cuando la
   transportadora recibe el paquete.
10. **Modelos guardados**: los niveles de prioridad y los seis archivos de `models/`.
11. **Conclusiones y limitaciones**: qué responde el modelo, qué probaría la siguiente versión y sus
    límites.

## Cómo correrlo

Tarda entre 30 minutos y una hora, casi todo en la búsqueda de hiperparámetros. Necesita una cuenta de
Google con permiso de lectura sobre el proyecto de BigQuery, y se puede correr de tres formas: en
Google Colab, en VS Code con la extensión de Google Colab o en un PC con
`gcloud auth application-default login`. La nota «Cómo ejecutar este notebook», al principio, tiene
los pasos. No necesita ningún archivo en el computador.
