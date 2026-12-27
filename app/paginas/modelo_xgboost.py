import streamlit as st

from formulario import formulario_pedido, mostrar_prioridad, tarjeta_modelo
from conexion import prioridad


st.title ("Modelo XGBoost")
tarjeta_modelo(
    "XGBoost es un algoritmo de aprendizaje automático que utiliza árboles de decisión para realizar predicciones. "
    "Así estima el riesgo de que el pedido llegue tarde y le asigna una prioridad: alta, media o baja.")

pedido = formulario_pedido()
if pedido:
    mostrar_prioridad(prioridad("al_comprar", "XGBoost", pedido))