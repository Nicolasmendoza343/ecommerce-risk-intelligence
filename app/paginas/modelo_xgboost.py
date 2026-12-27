import streamlit as st

from formulario import elegir_momento, tarjeta_modelo, vistas_modelo


st.title("Modelo XGBoost")
momento = elegir_momento("momento_xgboost")

tarjeta_modelo(
    "XGBoost usa cientos de árboles de decisión pequeños que le hacen preguntas al pedido, como qué tan lejos va o en qué estado está el cliente, "
    "y suma las respuestas de todos para estimar el riesgo de que llegue tarde y asignarle una prioridad alta, media o baja.")

vistas_modelo(momento, "XGBoost")
