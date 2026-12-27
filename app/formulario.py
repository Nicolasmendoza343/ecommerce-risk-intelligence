import streamlit as st

from datos import cargar_pedidos, nombre_estado


def formulario_pedido():
    # Muestra el formulario. Devuelve los datos del pedido al oprimir el botón; si no, None
    pedidos = cargar_pedidos()
    estados = sorted(pedidos["estado_cliente"].unique())

    with st.form("pedido"):
        st.subheader("¿De dónde a dónde va?")
        col1, col2, col3 = st.columns(3)
        estado_cliente = col1.selectbox("Estado del cliente", estados, index=estados.index("SP"), format_func=nombre_estado)
        estado_vendedor = col2.selectbox("Estado del vendedor", estados, index=estados.index("SP"), format_func=nombre_estado)
        distancia_km = col3.number_input("Distancia entre ambos (km)", min_value=0.0, value=436.0)

        enviar = st.form_submit_button("Calcular riesgo", type="primary")

    if not enviar:
        return None

    return {
        "estado_cliente": estado_cliente,
        "estado_vendedor": estado_vendedor,
        "distancia_km": distancia_km,
    }