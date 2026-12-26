# notebooks

Aquí está `riesgo_retraso_pedidos.ipynb`, el notebook donde se hace el trabajo de machine learning.
Cuenta el proyecto de principio a fin, así que es el mejor lugar para empezar si quieres entender qué
hicimos y por qué lo decidimos así.

## Dónde encaja

```
silver ──▶ notebook ──▶ modelos entrenados ──▶ app (página de predicción)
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

1. **El problema de negocio**: qué queremos predecir y por qué le sirve a la tienda.
2. **Contexto y pipeline**: de dónde vienen los datos y cómo llegan a BigQuery.
3. **Esquema**: las tablas de silver y cómo se relacionan.
4. **Importación**: trae cada tabla silver a un DataFrame de pandas.
5. **Análisis exploratorio**: revisa cada tabla por separado (vacíos, rangos y distribuciones) y
   define qué es llegar tarde: al menos un día después del día prometido.
6. **Limpieza y tabla final**: arma la tabla de pedidos con la etiqueta y 16 variables, como el plazo
   prometido, el peso, el volumen, la distancia y la forma de pago.
7. **Modelado**: entrena una regresión logística, XGBoost y una red neuronal (en curso).
8. **Evaluación**: compara los tres modelos con la matriz de confusión y sus métricas (en curso).
9. **Conclusiones**: qué significa el resultado para el negocio (en curso).

## Cómo correrlo

Está pensado para Google Colab. Al empezar pide entrar con una cuenta de Google que tenga permiso de
lectura sobre el proyecto de BigQuery, y desde ahí lee las tablas silver. No necesita ningún archivo
en el computador.
