import streamlit as st

from formulario import elegir_momento, tarjeta_modelo, vistas_modelo


st.title("Modelo XGBoost")
momento = elegir_momento("momento_xgboost")

tarjeta_modelo(
    "XGBoost junta cientos de árboles de decisión pequeños, y cada uno le hace un par de preguntas al pedido, como qué tan lejos va o en qué estado está el cliente. "
    "Sumando lo que dicen todos estima el riesgo de que llegue tarde y le asigna una prioridad alta, media o baja.")

vistas_modelo(momento, "XGBoost")
