import streamlit as st

from formulario import formulario_pedido, mostrar_prioridad, tarjeta_modelo
from conexion import prioridad


st.title ("Modelo de Redes Neuronales")

tarjeta_modelo(
    "Las redes neuronales son un modelo de aprendizaje automático que utiliza nodos (neuronas) interconectados en una estructura que simula el funcionamiento del cerebro humano. "
    "Así el modelo aprende combinaciones difíciles de ver a simple vista, estima el riesgo de que el pedido llegue tarde y le asigna una prioridad: alta, media o baja.")

pedido = formulario_pedido()
if pedido:
    mostrar_prioridad(prioridad("al_comprar", "Red neuronal", pedido))