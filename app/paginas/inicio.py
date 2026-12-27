import plotly.express as px
import streamlit as st
import pandas as pd

from conexion import cargar_evaluacion
from datos import cargar_pedidos, nombre_estado, nombre_categoria, COORDENADAS

ROJO = "#CC0000"
ESCALA = ["#F29B9B", ROJO, "#7A0000"]

# Unificamos la forma de mostrar los numeros y porcentajes
def miles(numero):
    return f"{numero:,.0f}".replace(",", ".")
def porcentaje(numero):
    return f"{numero:.1f} %".replace(".", ",")

# 
def resumir(tabla, columna):
    #Porcentaje de retraso y cantidad de pedidos de cada grupo.
    resumen = tabla.groupby(columna, observed=True)["tarde"].agg(["mean", "size"]).reset_index()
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
    figura = px.bar(
        datos, 
        x="retraso", 
        y="estado_cliente", 
        hover_data=["pedidos"],
        color="retraso",
        color_continuous_scale=ESCALA,
        labels={"estado_cliente": "Estado", "retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_layout(coloraxis_showscale=False)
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
        color="retraso",
        color_continuous_scale=ESCALA,
        labels={"rango": "Distancia (km)", "retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_layout(coloraxis_showscale=False)
    return figura

def grafica_categorias(tabla):
    datos = resumir(tabla, "categoria")
    datos = datos[datos["pedidos"] >= 300].nlargest(10, "retraso").sort_values("retraso")
    if datos.empty:
        return None
    datos["categoria"] = datos["categoria"].map(nombre_categoria)
    figura = px.bar(
        datos, 
        x="retraso", 
        y="categoria", 
        hover_data=["pedidos"],
        color="retraso",
        color_continuous_scale=ESCALA,
        labels={"categoria": "Categoría", "retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_layout(coloraxis_showscale=False)
    return figura

def grafica_mapa(tabla):
    datos = resumir(tabla, "estado_cliente")
    datos["lat"] = datos["estado_cliente"].map(lambda estado: COORDENADAS[estado][0])
    datos["lon"] = datos["estado_cliente"].map(lambda estado: COORDENADAS[estado][1])
    datos["nombre"] = datos["estado_cliente"].map(nombre_estado)
    figura = px.scatter_geo(
        datos, lat="lat", lon="lon", size="pedidos", color="retraso", hover_name="nombre",
        hover_data={"lat": False, "lon": False, "pedidos": True, "retraso": ":.1f"},
        color_continuous_scale=["#F29B9B", ROJO, "#7A0000"], size_max=45, scope="south america",
        labels={"retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_geos(fitbounds="locations", showcountries=True, countrycolor="#C9A3A3", showland=True,
                       landcolor="#F3E1E1", showocean=False)
    figura.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=480)
    return figura


# ---------- Portada ----------
with st.container(key="portada"):
    texto, imagen = st.columns([2, 1], vertical_alignment="center")
    texto.title("¿Qué pedidos van a llegar tarde?")
    texto.write("PrevIA usa Machine Learning para anticipar el retraso en logística antes del despacho.")
    imagen.image("app/assets/logo.svg", width=260)

st.subheader("Conoce PrevIA", anchor=False)
que_es, como_funciona = st.columns(2)

with que_es.container(key="card_que_es", height="stretch"):
    st.subheader("¿Qué es PrevIA?")
    st.write("PrevIA es una herramienta de Machine Learning que identifica qué pedidos tienen más riesgo de llegar tarde. "
             "Se entrena con datos históricos de pedidos y sus tiempos de entrega, "
             "y aprende a identificar patrones que indican retrasos.")

with como_funciona.container(key="card_como_funciona", height="stretch"):
    st.subheader("¿Cómo funciona?")
    st.write("PrevIA analiza los datos de cada pedido, como la ubicación del cliente, la categoría del producto, "
            "el tiempo de entrega prometido y otros factores. "
            "Luego, tres modelos de Machine Learning estiman el riesgo de que llegue tarde y cada uno le asigna una prioridad para su revisión.")


# ---------- Lo que logramos ----------
ev = cargar_evaluacion()
modelo = ev["recomendado"]
al_comprar = ev["curva"]["al_comprar"][modelo["al_comprar"]][19]
al_despachar = ev["curva"]["al_despachar"][modelo["al_despachar"]][19]

with st.container(key="card_logros"):
    st.subheader("Lo que logramos")
    st.caption("Si el equipo de logística solo alcanza a revisar el 20 % de los pedidos, "
                "el modelo le encuentra estos retrasos (al azar encontraría 20 de cada 100).")
    c1, c2, c3 = st.columns(3)
    c1.metric("Al comprar", f"{al_comprar:.0f} de cada 100", f"{al_comprar - 20:.0f} más que al azar")
    c2.metric("Al despachar", f"{al_despachar:.0f} de cada 100", f"{al_despachar - 20:.0f} más que al azar")
    c3.metric("Con el mismo equipo y tiempo", f"{al_despachar / 20:.1f} veces".replace(".", ","),
                "más retrasos atrapados antes de llegar tarde")

# ---------- Filtros ----------
st.subheader("Explora los datos", anchor=False)
st.caption("Usa los filtros: las cifras y las gráficas de abajo cambian con ellos.")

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
    "Categoría", sorted(pedidos["categoria"].unique()), placeholder="Todas",format_func=nombre_categoria)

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
    ("Llegan antes de lo prometido", f"{miles(-tabla['dias_frente_prometido'].median())} días"),
    ("Plazo prometido", f"{miles(tabla['plazo_prometido_dias'].median())} días"),
]
for numero, (columna, (nombre, valor)) in enumerate(zip(st.columns(4), cifras), start=1):
    with columna.container(key=f"card_{numero}"):
        st.metric(nombre, valor)

# ---------- Gráficas ----------
# ¿Dónde? Mapa y estados
mapa, estados_top = st.columns([3, 2])
with mapa.container(key="card_mapa", height="stretch"):
    st.subheader("Dónde se concentra el retraso")
    st.plotly_chart(grafica_mapa(tabla), config={"scrollZoom": False})
with estados_top.container(key="card_estados", height="stretch"):
    st.subheader("Estados con más retraso")
    st.plotly_chart(grafica_estados(tabla))

# ¿Cuándo? Meses, a todo el ancho
with st.container(key="card_meses"):
    st.subheader("Retraso por mes")
    st.plotly_chart(grafica_meses(tabla))

# ¿En qué casos? Distancia y categorías
distancia, categorias_top = st.columns(2)
with distancia.container(key="card_distancia", height="stretch"):
    st.subheader("Retraso según la distancia")
    st.plotly_chart(grafica_distancia(tabla))
with categorias_top.container(key="card_categorias", height="stretch"):
    st.subheader("Categorías con más retraso")
    figura = grafica_categorias(tabla)
    if figura is None:
        st.info("Ninguna categoría llega a 300 pedidos con estos filtros.")
    else:
        st.plotly_chart(figura)