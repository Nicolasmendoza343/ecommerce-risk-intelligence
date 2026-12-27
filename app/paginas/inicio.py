import plotly.express as px
import streamlit as st
import pandas as pd

from conexion import cargar_evaluacion
from datos import ESTADOS, cargar_pedidos, contornos_estados, nombre_estado, nombre_categoria
from formulario import EN_FRASE, MOMENTOS, elegir_momento, lectura

ROJO = "#CC0000"
ESCALA = ["#F29B9B", ROJO, "#7A0000"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                "septiembre", "octubre", "noviembre", "diciembre"]

# Unificamos la forma de mostrar los numeros y porcentajes
def miles(numero):
    return f"{numero:,.0f}".replace(",", ".")
def porcentaje(numero):
    return f"{numero:.1f} %".replace(".", ",")
def mes_largo(fecha):
    return f"{MESES_LARGOS[fecha.month - 1]} de {fecha.year}"

#
def resumir(tabla, columna):
    #Porcentaje de retraso y cantidad de pedidos de cada grupo.
    resumen = tabla.groupby(columna, observed=True)["tarde"].agg(["mean", "size"]).reset_index()
    resumen.columns = [columna, "retraso", "pedidos"]
    resumen["retraso"] = resumen["retraso"].astype(float) * 100
    return resumen


def meses_desde_2017(tabla):
    # En 2016 casi no hay pedidos, así que la gráfica empieza en 2017
    return resumir(tabla[tabla["mes_compra"] >= "2017-01-01"], "mes_compra")


def grafica_meses(datos):
    datos = datos.assign(mes=[f"{MESES[m.month - 1]} {m.year}" for m in datos["mes_compra"]])
    figura = px.line(datos, x="mes_compra", y="retraso", markers=True, line_shape="spline", custom_data=["mes", "pedidos"],
                     labels={"mes_compra": "Mes de compra", "retraso": "Llegaron tarde (%)"})
    figura.update_traces(line_color=ROJO,
                         hovertemplate="%{customdata[0]}<br>Llegaron tarde: %{y:.1f} %<br>Pedidos: %{customdata[1]:,}<extra></extra>")
    # Las fechas en español, una de cada tres para que no se amontonen
    figura.update_xaxes(tickvals=datos["mes_compra"][::3], ticktext=datos["mes"][::3])
    figura.update_yaxes(rangemode="tozero")
    figura.update_layout(separators=",.")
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
    figura.update_layout(coloraxis_showscale=False, separators=",.")
    return figura

def resumir_rangos(tabla, columna, cortes, nombres):
    # Se ponen rangos para que la gráfica sea más legible; inf es infinito, o sea, sin tope
    rangos = pd.cut(tabla[columna], cortes, labels=nombres, include_lowest=True)
    # agrega la columna de rangos y elimina los pedidos sin dato
    return resumir(tabla.assign(rango=rangos).dropna(subset=["rango"]), "rango")

def grafica_rangos(datos, titulo):
    # Gráfica de barras con los rangos y el porcentaje de pedidos que llegaron tarde
    figura = px.bar(
        datos,
        x="rango",
        y="retraso",
        hover_data=["pedidos"],
        color="retraso",
        color_continuous_scale=ESCALA,
        labels={"rango": titulo, "retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_layout(coloraxis_showscale=False, separators=",.")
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
    figura.update_layout(coloraxis_showscale=False, separators=",.")
    return figura

def grafica_mapa(datos):
    datos = datos.assign(nombre=datos["estado_cliente"].map(nombre_estado))
    figura = px.choropleth(
        datos, geojson=contornos_estados(), locations="estado_cliente", featureidkey="properties.sigla",
        color="retraso", hover_name="nombre", hover_data={"estado_cliente": False, "pedidos": True, "retraso": ":.1f"},
        color_continuous_scale=ESCALA, labels={"retraso": "Llegaron tarde (%)", "pedidos": "Pedidos"})
    figura.update_geos(fitbounds="locations", visible=False)
    figura.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=440, separators=",.",
                         coloraxis_colorbar=dict(title="%", thickness=12))
    return figura


pedidos = cargar_pedidos()

# ---------- Portada ----------
with st.container(key="portada"):
    texto, imagen = st.columns([2, 1], vertical_alignment="center")
    texto.title("¿Qué pedidos van a llegar tarde?")
    texto.write("Entrenamos tres modelos con los pedidos de Olist para ordenarlos según su riesgo de llegar tarde, "
                "y así saber cuáles revisar primero.")
    imagen.image("app/assets/logo.svg", width=260)

# ---------- Contexto ----------
st.subheader("Sobre el proyecto", anchor=False)
meses = meses_desde_2017(pedidos)
pico = meses.loc[meses["retraso"].idxmax()]
negocio, problema, solucion = st.columns(3)

with negocio.container(key="card_negocio", border=True, height="stretch"):
    st.subheader("El negocio")
    st.write("Olist es una tienda en línea de Brasil donde venden negocios pequeños de todo el país, "
             "y cuando alguien compra la página le promete una fecha de entrega.")

with problema.container(key="card_problema", border=True, height="stretch"):
    st.subheader("El problema")
    st.write(f"De los {miles(len(pedidos))} pedidos entregados, el {porcentaje(pedidos['tarde'].mean() * 100)} "
             f"llegó después de la fecha prometida, y en {mes_largo(pico['mes_compra'])} llegó a {porcentaje(pico['retraso'])}. "
             "Como no es posible revisar todos los pedidos, hay que escoger cuáles revisar primero.")

with solucion.container(key="card_solucion", border=True, height="stretch"):
    st.subheader("Lo que hacemos")
    st.write("Le damos a cada pedido una prioridad alta, media o baja según su riesgo de llegar tarde, "
             "primero cuando se realiza la compra y otra vez cuando el vendedor lo entrega a la transportadora, "
             "ya que en ese momento se conoce cuánto se demoró en hacerlo.")


# ---------- Lo que logramos ----------
st.subheader("Resultado en la prueba", anchor=False)
ev = cargar_evaluacion()
momento = elegir_momento("momento_inicio")
modelo = ev["recomendado"][momento]
encontrados = ev["curva"][momento][modelo][19]
alta = ev["prioridades"][momento][modelo]["alta"]

with st.container(key="card_logros", border=True):
    st.caption("Si el equipo revisa el 20 % de los pedidos y los escoge al azar, encuentra 20 de cada 100 retrasos, "
               f"en cambio si empieza por los que {EN_FRASE[modelo]} marca con más riesgo "
               f"{MOMENTOS[momento].lower()}, encuentra {encontrados:.0f}.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Retrasos encontrados", f"{encontrados:.0f} de cada 100", f"{encontrados - 20:.0f} más que al azar")
    c2.metric("Frente a escoger al azar", f"{encontrados / 20:.1f} veces".replace(".", ","),
              "más retrasos en los mismos pedidos")
    c3.metric("Prioridad alta", f"{alta['% de los retrasos']:.0f} % de los retrasos",
              f"en el {alta['% de los pedidos']:.0f} % de los pedidos")

# ---------- Filtros ----------
st.subheader("Explora los datos", anchor=False)
st.caption("Las cifras y las gráficas de abajo cambian según los filtros que escojas.")

meses_compra = sorted(pedidos["mes_compra"].unique())

filtro_mes, filtro_estado, filtro_categoria = st.columns(3)
desde, hasta = filtro_mes.select_slider(
    "Meses de compra", meses_compra, value=(meses_compra[0], meses_compra[-1]),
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
total = tabla["tarde"].mean() * 100
cifras = [
    ("Pedidos entregados", miles(len(tabla))),
    ("Llegaron tarde", porcentaje(total)),
    ("Llegan antes de lo prometido", f"{miles(-tabla['dias_frente_prometido'].median())} días"),
    ("Plazo prometido típico", f"{miles(tabla['plazo_prometido_dias'].median())} días"),
]
for numero, (columna, (nombre, valor)) in enumerate(zip(st.columns(4), cifras), start=1):
    with columna.container(key=f"card_{numero}", border=True):
        st.metric(nombre, valor)

# ---------- Gráficas ----------
por_estado = resumir(tabla, "estado_cliente")
peor = por_estado.loc[por_estado["retraso"].idxmax()]

# ¿Dónde? Mapa y estados
mapa, estados_top = st.columns([3, 2])
with mapa.container(key="card_mapa", border=True, height="stretch"):
    st.subheader("Dónde se concentra el retraso")
    st.caption("Porcentaje de pedidos que llegaron tarde, por estado del cliente.")
    st.plotly_chart(grafica_mapa(por_estado), config={"scrollZoom": False})
    texto = f"{ESTADOS[peor['estado_cliente']]} es el estado con más retraso, con el {porcentaje(peor['retraso'])}"
    sp = por_estado[por_estado["estado_cliente"] == "SP"]
    if not sp.empty and peor["estado_cliente"] != "SP":
        texto += (f", mientras que São Paulo, que tiene {miles(sp['pedidos'].iloc[0])} pedidos, "
                  f"llega al {porcentaje(sp['retraso'].iloc[0])}")
    lectura(texto + ".")
with estados_top.container(key="card_estados", border=True, height="stretch"):
    st.subheader("Estados con más retraso")
    st.caption("Los diez con el porcentaje más alto.")
    st.plotly_chart(grafica_estados(tabla))
    if len(por_estado) > 1:
        lectura(f"En {ESTADOS[peor['estado_cliente']]} el retraso es {peor['retraso'] / total:.1f} veces ".replace(".", ",") +
                f"el de todos los pedidos, que está en {porcentaje(total)}.")

# ¿Cuándo y qué tan lejos? Meses y distancia
meses_tabla = meses_desde_2017(tabla)
distancia = resumir_rangos(tabla, "distancia_km", [0, 100, 500, 1000, 2000, float("inf")],
                           ["0 a 100", "100 a 500", "500 a 1000", "1000 a 2000", "Más de 2000"])
por_meses, por_distancia = st.columns(2)
with por_meses.container(key="card_meses", border=True, height="stretch"):
    st.subheader("Retraso por mes")
    st.caption("Empieza en 2017 porque en 2016 hay muy pocos pedidos.")
    if meses_tabla.empty:
        st.info("Con estos filtros no hay pedidos desde 2017.")
    else:
        st.plotly_chart(grafica_meses(meses_tabla))
    if len(meses_tabla) >= 3:
        orden = meses_tabla.sort_values("retraso", ascending=False)
        primero, segundo, ultimo = orden.iloc[0], orden.iloc[1], orden.iloc[-1]
        lectura(f"El mes con más retraso fue {mes_largo(primero['mes_compra'])}, con {porcentaje(primero['retraso'])}, "
                f"seguido de {mes_largo(segundo['mes_compra'])}, con {porcentaje(segundo['retraso'])}, "
                f"mientras que el más bajo fue {mes_largo(ultimo['mes_compra'])}, con {porcentaje(ultimo['retraso'])}.")
with por_distancia.container(key="card_distancia", border=True, height="stretch"):
    st.subheader("Retraso según la distancia")
    st.caption("Distancia en línea recta entre vendedor y cliente.")
    st.plotly_chart(grafica_rangos(distancia, "Distancia (km)"))
    cerca, lejos = distancia.iloc[0], distancia.iloc[-1]
    if len(distancia) > 1:
        lectura(f"En las distancias de {cerca['rango'].lower()} km llega tarde el {porcentaje(cerca['retraso'])} de los pedidos, "
                f"mientras que en las de {lejos['rango'].lower()} km llega tarde el {porcentaje(lejos['retraso'])}.")

# ¿Qué y con cuánto plazo? Categorías y plazo prometido
plazo = resumir_rangos(tabla, "plazo_prometido_dias", [0, 15, 20, 25, 30, float("inf")],
                       ["Hasta 15", "16 a 20", "21 a 25", "26 a 30", "Más de 30"])
categorias_top, por_plazo = st.columns(2)
with categorias_top.container(key="card_categorias", border=True, height="stretch"):
    st.subheader("Categorías con más retraso")
    st.caption("Solo categorías con al menos 300 pedidos.")
    figura = grafica_categorias(tabla)
    if figura is None:
        st.info("Ninguna categoría llega a 300 pedidos con estos filtros.")
    else:
        st.plotly_chart(figura)
        top = resumir(tabla, "categoria").query("pedidos >= 300").nlargest(10, "retraso")
        lectura(f"{nombre_categoria(top['categoria'].iloc[0])} es la categoría que más se retrasa, "
                f"con {porcentaje(top['retraso'].iloc[0])} en {miles(top['pedidos'].iloc[0])} pedidos.")
with por_plazo.container(key="card_plazo", border=True, height="stretch"):
    st.subheader("Retraso según el plazo prometido")
    st.caption("Días entre la compra y la fecha prometida.")
    st.plotly_chart(grafica_rangos(plazo, "Plazo (días)"))
    peor_plazo = plazo.loc[plazo["retraso"].idxmax()]
    lectura(f"Los pedidos con plazos de {peor_plazo['rango'].lower()} días son los que más se retrasan, "
            f"con {porcentaje(peor_plazo['retraso'])}.")
