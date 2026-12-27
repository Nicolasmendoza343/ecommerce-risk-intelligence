import streamlit as st

from formulario import formulario_pedido

st.title ("Modelo de Regresión Logística")

pedido = formulario_pedido()

if pedido: 
    st.write(pedido)
    