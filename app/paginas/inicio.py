import plotly.express as px
import streamlit as st
import pandas as pd

from datos import cargar_pedidos, nombre_estado

ROJO = "#CC0000"


def miles(numero):
    return f"{numero:,.0f}".replace(",", ".")

def porcentaje(numero):
    return f"{numero:.1f} %".replace(".", ",")

def resumir(tabla, columna):
    """Porcentaje de retraso y cantidad de pedidos de cada grupo."""
    resumen = tabla.groupby(columna)["tarde"].agg(["mean", "size"]).reset_index()
    resumen.columns = [columna, "retraso", "pedidos"]
    resumen["retraso"] = resumen["retraso"].astype(float) * 100
    return resumen


def grafica_meses(tabla):
    # En 2016 casi no hay pedidos, así que la gráfica empieza en 2017
    datos = resumir(tabla[tabla["mes_compra"] >= "2017-01-01"], "mes_compra")
    figura = px.line(datos, x="mes_compra", y="retraso", markers=True, hover_data=["pedidos"],
                     labels={"mes_compra": "Mes de compra", "retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_traces(line_color=ROJO)
    figura.update_yaxes(rangemode="tozero")
    return figura


def grafica_estados(tabla):
    datos = resumir(tabla, "estado_cliente").nlargest(10, "retraso").sort_values("retraso")
    datos["estado_cliente"] = datos["estado_cliente"].map(nombre_estado)
    figura = px.bar(datos, x="retraso", y="estado_cliente", hover_data=["pedidos"],
                    labels={"estado_cliente": "Estado", "retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_traces(marker_color=ROJO)
    return figura

def grafica_distancia(tabla):
    # Se ponen rangos de distancia para que la gráfica sea más legible
    rangos = pd.cut( 
        tabla["distancia_km"],
        [0,100,500,1000, float("inf")], # inf refiere a infinito o sin tope
        labels=["0 a 100", "100 a 500", "500 a 1000", "Más de 1000"],
        include_lowest=True,
    )
    # agrega la columna de rangos y elimina los pedidos sin distancia
    tabla = tabla.assign(rango=rangos).dropna(subset=["rango"])
    datos = resumir(tabla, "rango")
    # Gráfica de barras con los rangos de distancia y el porcentaje de pedidos que llegaron tarde
    figura = px.bar(
        datos,
        x="rango",
        y="retraso",
        hover_data=["pedidos"],
        labels={"rango": "Distancia (km)", "retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_traces(marker_color=ROJO)
    return figura


# ---------- Portada ----------
with st.container(key="portada"):
    texto, imagen = st.columns([2, 1], vertical_alignment="center")
    texto.title("¿Qué pedidos van a llegar tarde?")
    texto.write("PrevIA usa Machine Learning para anticipar el retraso antes del despacho.")
    imagen.image("app/assets/logo.svg", width=260)

# ---------- Filtros ----------
pedidos = cargar_pedidos()
meses = sorted(pedidos["mes_compra"].unique())

filtro_mes, filtro_estado, filtro_categoria = st.columns(3)
desde, hasta = filtro_mes.select_slider(
    "Meses de compra", meses, value=(meses[0], meses[-1]),
    format_func=lambda mes: mes.strftime("%m/%Y"))
estados = filtro_estado.multiselect(
    "Estado del cliente", sorted(pedidos["estado_cliente"].unique()), 
    placeholder="Todos", format_func=nombre_estado)
categorias = filtro_categoria.multiselect(
    "Categoría", sorted(pedidos["categoria"].unique()), placeholder="Todas")

tabla = pedidos[pedidos["mes_compra"].between(desde, hasta)]
if estados:
    tabla = tabla[tabla["estado_cliente"].isin(estados)]
if categorias:
    tabla = tabla[tabla["categoria"].isin(categorias)]
if tabla.empty:
    st.warning("No hay pedidos con esos filtros.")
    st.stop()

# ---------- Tarjetas ----------
cifras = [
    ("Pedidos entregados", miles(len(tabla))),
    ("Llegaron tarde", porcentaje(tabla["tarde"].mean() * 100)),
    ("Días frente a lo prometido", miles(tabla["dias_frente_prometido"].median())),
    ("Plazo prometido", f"{miles(tabla['plazo_prometido_dias'].median())} días"),
]
for numero, (columna, (nombre, valor)) in enumerate(zip(st.columns(4), cifras), start=1):
    with columna.container(key=f"card_{numero}"):
        st.metric(nombre, valor)

# ---------- Gráficas ----------
izquierda, derecha = st.columns(2)
with izquierda.container(key="card_meses"):
    st.subheader("Retraso por mes")
    st.plotly_chart(grafica_meses(tabla))
with derecha.container(key="card_estados"):
    st.subheader("Estados con más retraso")
    st.plotly_chart(grafica_estados(tabla))
with st.container(key="card_distancia"):
    st.subheader("Retraso según la distancia")
    st.plotly_chart(grafica_distancia(tabla))