import streamlit as st

from formulario import elegir_momento, tarjeta_modelo, vistas_modelo


st.title("Modelo de Redes Neuronales")
momento = elegir_momento("momento_red")

tarjeta_modelo(
    "La red neuronal pasa los datos del pedido por una capa de neuronas, y cada una reacciona a una combinación distinta, como un pedido que va lejos con poco plazo. "
    "Con eso estima el riesgo de que llegue tarde y le asigna una prioridad alta, media o baja.")

vistas_modelo(momento, "Red neuronal")
