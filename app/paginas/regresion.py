import streamlit as st

from formulario import formulario_pedido, mostrar_prioridad, tarjeta_modelo
from conexion import prioridad


st.title ("Modelo de Regresión Logística")

tarjeta_modelo(
    "La regresión logística le da un peso a cada dato del pedido, como la distancia o el plazo, y los suma para estimar el riesgo de que llegue tarde. Según ese riesgo, asigna una prioridad: alta, media o baja.")

pedido = formulario_pedido()
if pedido:
    mostrar_prioridad(prioridad("al_comprar", "Regresión logística", pedido))
    
