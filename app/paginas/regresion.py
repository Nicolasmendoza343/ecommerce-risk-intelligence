import streamlit as st

from formulario import elegir_momento, tarjeta_modelo, vistas_modelo


st.title("Modelo de Regresión Logística")
momento = elegir_momento("momento_regresion")

tarjeta_modelo(
    "La regresión logística le da un peso a cada dato del pedido, como la distancia o el plazo, y los suma para estimar el riesgo de que llegue tarde. Según ese riesgo, le asigna una prioridad alta, media o baja.")

vistas_modelo(momento, "Regresión logística")
