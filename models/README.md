# Modelos de riesgo de retraso · v1.0

Seis modelos que le dicen a un gestor de logística qué pedidos de Olist tienen más riesgo de llegar
después de la fecha prometida, para que actúe antes: tres algoritmos, cada uno entrenado en dos
momentos del pedido. El cliente no ve nada de esto.

| Momento | Qué sabe del pedido |
| --- | --- |
| Al comprar | Productos, precio, flete, peso, volumen, estados, distancia, plazo prometido, pago y día de la semana |
| Al despachar | Lo mismo, más la aprobación del pago, los días hasta la transportadora, la fecha límite de envío y los días que quedan |

| Archivo | Qué es |
| --- | --- |
| `al_comprar_logistica.joblib`, `al_despachar_logistica.joblib` | Regresión logística con `class_weight='balanced'`. Es la recomendada en los dos momentos |
| `al_comprar_xgboost.joblib`, `al_despachar_xgboost.joblib` | XGBoost |
| `al_comprar_red.joblib`, `al_despachar_red.joblib` | Red neuronal (`MLPClassifier`) |
| `evaluacion.json` | Los resultados con la prueba que muestra la app |

Cada modelo va dentro de un `Pipeline` de scikit-learn que también rellena los vacíos, escala las
numéricas y codifica las categóricas.

## Qué entrega

No entrega un porcentaje, porque la probabilidad sale inflada: el entrenamiento le dio más peso a
los retrasos. Entrega una prioridad, con límites propios de cada modelo:

- **Alta:** el pedido está entre el 10 % más riesgoso de la validación. Se atiende primero.
- **Media:** el modelo lo marca, pero no es de los más riesgosos. Se vigila.
- **Baja:** el modelo no lo marca.

## Qué guarda cada archivo

Cada `.joblib` es un diccionario con `modelo` (el pipeline), `nombre`, `version`, `momento`,
`columnas` (las que espera, en orden), `limite_media`, `limite_alta`, `entrenado_con`, `librerias`
y `prueba` (sus resultados).

`evaluacion.json` trae `pedidos_prueba`, `inicio_prueba`, `recomendado` (el modelo de cada
momento), `curva` (cuántos retrasos encuentra revisando del 1 al 100 % de los pedidos), `pesos`
(las columnas que más suben el riesgo en la regresión logística), `prioridades` (pedidos y
retrasos en cada prioridad) y `detalle` (las métricas de los seis modelos).

Ninguno guarda pedidos: solo modelos y resultados agregados.

## Con qué se entrenó

Compras del 3 de octubre de 2016 al 31 de mayo de 2018 del
[dataset público de Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce): 77 866
pedidos, 7.5 % tarde. Los hiperparámetros y los límites se eligieron con cuatro cortes por fecha
dentro de ese periodo.

## Preparación de las columnas

Es la misma en los seis modelos y va dentro del pipeline, así que se ajusta solo con el entrenamiento:

- **Numéricas:** se llenan los vacíos con la mediana y se escalan. Al comprar son 9: plazo prometido,
  artículos, vendedores, precio, flete, peso, volumen, distancia y cuotas. Al despachar se suman 4:
  horas hasta aprobar el pago, días hasta la transportadora, días tarde frente al límite de envío y
  días que quedan para la fecha prometida.
- **Categóricas:** se convierten en columnas de 0 y 1, y un valor que no vio al entrenar queda en ceros. Con las numéricas quedan 145 columnas al comprar y 149 al despachar. Son 6: categoría, estado del cliente, estado
  del vendedor, si están en el mismo estado, tipo de pago y día de la semana.
- **Mes de compra:** el archivo lo pide en `columnas`, pero la preparación lo descarta, porque en los
  cortes los tres modelos salieron mejor sin él.

## Parámetros de cada modelo

Los mismos en los dos momentos:

| Modelo | Hiperparámetros elegidos | Lo que se probó | Balance de clases |
| --- | --- | --- | --- |
| Regresión logística | `C = 0.01`, `solver = 'lbfgs'`, `max_iter = 2000` | `C`: 0.0001, 0.001, 0.01, 0.1, 1, 10 y 100 | `class_weight = 'balanced'` |
| XGBoost | `n_estimators = 500`, `max_depth = 2`, `learning_rate = 0.05` | 200 o 500 árboles × profundidad 2, 3, 5, 7 o 9 × tasa 0.05 o 0.1 | `scale_pos_weight = 12.3`, la razón entre pedidos a tiempo y tarde |
| Red neuronal | una capa oculta de 64 neuronas ReLU, `alpha = 0.01`, `learning_rate_init = 0.001`, Adam | capas (32,), (64,), (256,), (64, 32), (256, 128) y (256, 128, 64) × `alpha` 0.0001 o 0.01 × tasa 0.001 o 0.01 | `sample_weight` balanceado, un peso por pedido |

La red usa `early_stopping`: aparta el 10 % del entrenamiento y se detiene después de 10 épocas sin
mejorar ahí. XGBoost y la red usan `random_state = 0`.

Cada combinación se calificó con `GridSearchCV`, el AUC-PR y cuatro cortes por fecha
(`TimeSeriesSplit`). Si dos modelos quedan a menos de 0.01 de AUC-PR, gana el más simple, en este
orden: regresión logística, XGBoost y red.

| AUC-PR promedio en los cortes | Al comprar | Al despachar |
| --- | --- | --- |
| Regresión logística | 0.177 | 0.331 |
| XGBoost | 0.179 | 0.336 |
| Red neuronal | 0.181 | 0.336 |

## Límites de prioridad

Cada modelo tiene los suyos, sobre la probabilidad que entrega:

| Modelo | Al comprar: media / alta | Al despachar: media / alta |
| --- | --- | --- |
| Regresión logística | 0.502 / 0.651 | 0.525 / 0.677 |
| XGBoost | 0.366 / 0.584 | 0.398 / 0.601 |
| Red neuronal | 0.364 / 0.581 | 0.407 / 0.605 |

El límite de la media es el más alto con el que el modelo todavía atrapa 60 de cada 100 retrasos en
los cortes. El de la alta es el percentil 90 de las probabilidades de los cortes.

## Resultados con la prueba

Compras de junio a agosto de 2018 (18 603 pedidos, 3.6 % tarde), que los modelos nunca vieron.

| | ROC-AUC al comprar | AUC-PR al comprar | ROC-AUC al despachar | AUC-PR al despachar |
| --- | --- | --- | --- | --- |
| Regresión logística | 0.695 | 0.073 | 0.830 | 0.247 |
| XGBoost | 0.601 | 0.065 | 0.848 | 0.502 |
| Red neuronal | 0.616 | 0.062 | 0.818 | 0.285 |

Con la regresión logística, la recomendada:

| | Al comprar | Al despachar |
| --- | --- | --- |
| ROC-AUC | 0.695 | 0.830 |
| Retrasos entre el 10 % más riesgoso | 21 % | 46 % |
| Retrasos entre el 20 % más riesgoso | 34 % | 68 % |
| Prioridad alta: de cada 100, llegan tarde | 6 | 13 |
| Prioridad baja: de cada 100, llegan tarde | 1.5 | 0.8 |

Las métricas de los seis modelos están en `evaluacion.json`, clave `detalle`, y en las secciones
8.2 y 9.2 del notebook.

## Límites

- Al comprar, el modelo encuentra cerca del doble de retrasos que revisar al azar, pero se le
  escapan muchos: lo que decide un retraso pasa después, en el despacho y el transporte.
- La mayoría de los avisos son falsas alarmas. Sirven para decidir qué mirar primero, no para
  actuar sobre cada pedido marcado.
- Los datos llegan hasta 2018. En la prueba el modelo ya veía más riesgo del que había, así que
  conviene reentrenarlo con datos recientes antes de usarlo en serio.
- Al despachar, XGBoost salió mejor con la prueba, pero empató en la validación. Es el candidato
  para la siguiente versión.

## Cómo se regenera

Correr el notebook `notebooks/riesgo_retraso_pedidos.ipynb` de principio a fin, con
scikit-learn 1.7.2 y xgboost 3.2.0. La sección 10 escribe los seis modelos y `evaluacion.json`.

## Cómo se carga

```python
import joblib

ficha = joblib.load("models/al_comprar_logistica.joblib")
p = ficha["modelo"].predict_proba(pedidos[ficha["columnas"]])[:, 1]
```

Un `.joblib` puede ejecutar código al abrirse: carga solo estos archivos, nunca uno que llegue de
otra persona.
