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

## Resultados con la prueba

Compras de junio a agosto de 2018 (18 603 pedidos, 3.6 % tarde), que los modelos nunca vieron.
Con la regresión logística, la recomendada:

| | Al comprar | Al despachar |
| --- | --- | --- |
| ROC-AUC | 0.695 | 0.830 |
| Retrasos entre el 10 % más riesgoso | 21 % | 46 % |
| Retrasos entre el 20 % más riesgoso | 34 % | 68 % |
| Prioridad alta: de cada 100, llegan tarde | 6 | 13 |
| Prioridad baja: de cada 100, llegan tarde | 2 | 1 |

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
