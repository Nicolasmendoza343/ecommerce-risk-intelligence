import streamlit as st

from formulario import elegir_momento, tarjeta_modelo, vistas_modelo


st.title("Modelo de Redes Neuronales")
momento = elegir_momento("momento_red")

tarjeta_modelo(
    "La red neuronal pasa los datos del pedido por una capa de neuronas que aprende a combinarlos, como cuando un pedido va lejos y además tiene poco plazo, "
    "y con eso estima el riesgo de que llegue tarde y le asigna una prioridad alta, media o baja.")

vistas_modelo(momento, "Red neuronal")
