import streamlit as st

from conexion import ARCHIVOS, cargar_evaluacion, cargar_modelo, leer_gold, opciones, prioridad

st.set_page_config(page_title="Riesgo de retraso en pedidos", layout="wide")
st.title("Riesgo de retraso en pedidos de e-commerce")
st.info("Prueba de conexión. Si las cuatro revisiones salen en verde, la app está lista para construirse.")

try:
    cargados = [cargar_modelo(momento, modelo) for momento in ["al_comprar", "al_despachar"] for modelo in ARCHIVOS]
    st.success(f"Modelos: {len(cargados)} de 6 cargados desde models/.")
except Exception as error:
    st.error(f"Modelos: no cargaron. {error}")

try:
    evaluacion = cargar_evaluacion()
    st.success(f"Evaluación: models/evaluacion.json leído, con {evaluacion['pedidos_prueba']} pedidos de prueba.")
except Exception as error:
    st.error(f"Evaluación: no se pudo leer. {error}")

try:
    pedidos = leer_gold("tablero_pedidos")
    st.success(f"BigQuery: {len(pedidos)} pedidos leídos de gold.tablero_pedidos.")
except Exception as error:
    st.error(f"BigQuery: no se pudo leer. Revisa la llave gcp_json en los Secrets. {error}")

try:
    listas = opciones("al_comprar")["listas"]
    ejemplo = {"estado_cliente": "RJ", "estado_vendedor": "SP", "categoria": listas["categoria"][0],
               "tipo_pago": listas["tipo_pago"][0], "dia_semana": listas["dia_semana"][0]}
    niveles = {modelo: prioridad("al_comprar", modelo, ejemplo) for modelo in ARCHIVOS}
    st.success("Predicción de ejemplo al comprar (cliente en RJ, vendedor en SP): "
               + ", ".join(f"{modelo}: {nivel}" for modelo, nivel in niveles.items()) + ".")
except Exception as error:
    st.error(f"Predicción: falló. {error}")
