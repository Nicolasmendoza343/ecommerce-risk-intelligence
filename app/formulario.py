import streamlit as st

from conexion import opciones
from datos import nombre_estado, nombre_categoria

PAGOS = {"credit_card": "Tarjeta de crédito", "boleto": "Boleto", "voucher": "Cupón", "debit_card": "Tarjeta débito"}
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

def formulario_pedido(momento="al_comprar"):
    datos = opciones(momento)
    listas, tipicos = datos["listas"], datos["tipicos"]

    with st.form(f"pedido_{momento}"):
        st.subheader("¿De dónde a dónde va?")
        col1, col2, col3 = st.columns(3)
        estado_cliente = col1.selectbox(
            "Estado del cliente", listas["estado_cliente"],
            index=listas["estado_cliente"].index("SP"), format_func=nombre_estado)
        estado_vendedor = col2.selectbox(
            "Estado del vendedor", listas["estado_vendedor"],
            index=listas["estado_vendedor"].index("SP"), format_func=nombre_estado)
        distancia_km = col3.number_input(
            "Distancia entre ambos (km)", min_value=0.0, value=tipicos["distancia_km"],
            help="Línea recta entre vendedor y cliente. La típica es de 444 km.")

        st.subheader("¿Qué se compró y en cuánto plazo?")
        col4, col5 = st.columns(2)
        categoria = col4.selectbox(
            "Categoría", listas["categoria"], index=listas["categoria"].index("cama_mesa_banho"), format_func=nombre_categoria)
        plazo_prometido_dias = col5.number_input(
            "Plazo prometido (días)", min_value=1, max_value=200,
            value=int(tipicos["plazo_prometido_dias"]), step=1)

        with st.expander("Más datos del pedido (opcional, ya vienen con valores típicos)"):
            c1, c2, c3 = st.columns(3)
            n_articulos = c1.number_input("Artículos", min_value=1, value=int(tipicos["n_articulos"]), step=1)
            n_vendedores = c2.number_input("Vendedores", min_value=1, value=int(tipicos["n_vendedores"]), step=1)
            cuotas = c3.number_input("Cuotas", min_value=1, max_value=24, value=int(tipicos["cuotas"]), step=1)
            precio_total = c1.number_input("Precio total (R$)", min_value=0.0, value=float(tipicos["precio_total"]))
            flete_total = c2.number_input("Flete total (R$)", min_value=0.0, value=float(tipicos["flete_total"]))
            peso_total_g = c3.number_input("Peso total (g)", min_value=0.0, value=float(tipicos["peso_total_g"]))
            volumen_total_cm3 = c1.number_input("Volumen total (cm³)", min_value=0.0, value=float(tipicos["volumen_total_cm3"]))
            tipo_pago = c2.selectbox("Tipo de pago", listas["tipo_pago"],
                                     index=listas["tipo_pago"].index("credit_card"), format_func=PAGOS.get)
            dia_semana = c3.selectbox("Día de la compra", listas["dia_semana"], index=1,
                                      format_func=lambda d: DIAS[d])
        enviar = st.form_submit_button("Calcular prioridad", type="primary")

    if not enviar:
        return None
    
    return{
        "estado_cliente": estado_cliente,
        "estado_vendedor": estado_vendedor,
        "distancia_km": distancia_km,
        "categoria": categoria,
        "plazo_prometido_dias": plazo_prometido_dias,
        "n_articulos": n_articulos,
        "n_vendedores": n_vendedores,
        "cuotas": cuotas,
        "precio_total": precio_total,
        "flete_total": flete_total,
        "peso_total_g": peso_total_g,
        "volumen_total_cm3": volumen_total_cm3,
        "tipo_pago": tipo_pago,
        "dia_semana": dia_semana,
        }
    
ACCIONES = {
    "alta": "Atiéndelo primero: confirma con el vendedor el estado del despacho.",
    "media": "Vigílalo: revisa el estado del pedido.",
    "baja": "Sin alerta por ahora: sigue el proceso normal.",
}
ICONOS = {"alta": ":material/warning:", "media": ":material/visibility:", "baja": ":material/check_circle:"}

def mostrar_prioridad(nivel):
    with st.container(key=f"prioridad_{nivel}"):
        st.header(f"{ICONOS[nivel]} Prioridad {nivel}", anchor=False)
        st.write(ACCIONES[nivel])
        
def tarjeta_modelo(texto):
    with st.container(key="card_modelo"):
        st.subheader("¿Qué es y cómo funciona?")
        st.write(texto)      