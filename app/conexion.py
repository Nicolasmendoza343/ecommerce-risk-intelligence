import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from google.cloud import bigquery
from google.oauth2 import service_account

MODELOS = Path(__file__).resolve().parent.parent / "models"
GOLD = "portfolio-datasets-517504.ecommerce_risk_intelligence_gold"
ARCHIVOS = {"Regresión logística": "logistica", "XGBoost": "xgboost", "Red neuronal": "red"}


@st.cache_resource
def cargar_modelo(momento, modelo):
    """Abre un modelo de models/: momento 'al_comprar' o 'al_despachar', modelo una llave de ARCHIVOS.

    Devuelve el diccionario que guarda el notebook: el modelo, sus columnas, los límites de
    prioridad (limite_media y limite_alta) y sus resultados con la prueba.
    """
    return joblib.load(MODELOS / f"{momento}_{ARCHIVOS[modelo]}.joblib")


@st.cache_data
def cargar_evaluacion():
    """Los resultados de la prueba que guarda el notebook: curva, pesos, prioridades y detalle."""
    return json.loads((MODELOS / "evaluacion.json").read_text(encoding="utf-8"))


@st.cache_data
def opciones(momento):
    """Las listas de cada selectbox, con los valores que conoce el modelo, y el valor típico de cada campo numérico."""
    preparar = cargar_modelo(momento, "Regresión logística")["modelo"].named_steps["preparar"]
    columnas = {nombre: lista for nombre, _, lista in preparar.transformers_}
    categorias = preparar.named_transformers_["categoricas"].categories_
    medianas = preparar.named_transformers_["numericas"].named_steps["rellenar"].statistics_
    return {"listas": {col: [v.item() if hasattr(v, "item") else v for v in valores]
                       for col, valores in zip(columnas["categoricas"], categorias)},
            "tipicos": {col: round(float(v), 1) for col, v in zip(columnas["numericas"], medianas)}}


def puntajes(momento, modelo, pedidos):
    """El puntaje de 0 a 1 que le da el modelo a cada pedido de la lista.

    Cada pedido es un diccionario con las columnas del modelo; las numéricas que falten toman su
    valor típico, y mismo_estado y mes_compra se calculan aquí.
    """
    m = cargar_modelo(momento, modelo)
    tabla = pd.DataFrame([{**opciones(momento)["tipicos"], **pedido} for pedido in pedidos])
    tabla["mismo_estado"] = tabla["estado_cliente"] == tabla["estado_vendedor"]
    # El modelo no usa el mes, pero la tabla tiene que traer la columna.
    tabla["mes_compra"] = None
    return m["modelo"].predict_proba(tabla[m["columnas"]])[:, 1]


def nivel(momento, modelo, puntaje):
    """'alta', 'media' o 'baja' según los límites que guardó el notebook para ese modelo."""
    m = cargar_modelo(momento, modelo)
    return "alta" if puntaje >= m["limite_alta"] else "media" if puntaje >= m["limite_media"] else "baja"


def prioridad(momento, modelo, datos):
    """'alta', 'media' o 'baja' para un pedido, con datos como en puntajes()."""
    return nivel(momento, modelo, puntajes(momento, modelo, [datos])[0])


@st.cache_resource
def _cliente():
    """Cliente de BigQuery con la llave gcp_json de los Secrets; sin ella, con las credenciales del entorno."""
    try:
        info = json.loads(st.secrets["gcp_json"])
    except (KeyError, FileNotFoundError):
        return bigquery.Client(project=GOLD.split(".")[0])
    credenciales = service_account.Credentials.from_service_account_info(info)
    return bigquery.Client(project=info["project_id"], credentials=credenciales)


@st.cache_data(ttl=3600)
def leer_gold(tabla):
    """Trae una tabla completa del dataset gold, por ejemplo leer_gold('tablero_pedidos')."""
    return _cliente().query(f"SELECT * FROM `{GOLD}.{tabla}`").to_dataframe(create_bqstorage_client=False)
