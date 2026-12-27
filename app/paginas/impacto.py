import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from conexion import cargar_evaluacion, prioridad
from datos import COLORES
from formulario import EN_FRASE, MOMENTOS, elegir_momento, lectura, mostrar_prioridad

NIVELES = ["alta", "media", "baja"]
COLOR_NIVEL = {"alta": "#CC0000", "media": "#E0A100", "baja": "#1E8E4E"}
FONDO_NIVEL = {"alta": "#F08A8A", "media": "#F5C76B", "baja": "#9FD3B3"}

# El pedido de la línea de tiempo: de São Paulo a Minas Gerais, 500 km, 24 días de plazo y límite de envío el día 6
EJEMPLO = {"estado_cliente": "MG", "estado_vendedor": "SP", "categoria": "cama_mesa_banho", "distancia_km": 500.0,
           "plazo_prometido_dias": 24, "tipo_pago": "credit_card", "dia_semana": 1}
LIMITE, PROMETIDO = 6, 24


def cuadros(encontrados, color):
    """Cien cuadros, uno por retraso; los de color son los que se encuentran."""
    figura = go.Figure(go.Scatter(
        x=[i % 10 for i in range(100)], y=[i // 10 for i in range(100)], mode="markers", hoverinfo="skip",
        marker=dict(symbol="square", size=17, color=[color if i < encontrados else "#EEEEEE" for i in range(100)])))
    figura.update_layout(height=230, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
    figura.update_xaxes(visible=False)
    figura.update_yaxes(visible=False, autorange="reversed")
    return figura


def barras_prioridad(reparto):
    """Qué parte de los pedidos y de los retrasos cae en cada prioridad."""
    datos = pd.DataFrame([{"fila": fila, "prioridad": nivel, "valor": reparto[nivel][f"% de los {fila.lower()}"]}
                          for fila in ["Retrasos", "Pedidos"] for nivel in NIVELES])
    figura = px.bar(datos, x="valor", y="fila", color="prioridad", orientation="h", text_auto=".0f",
                    color_discrete_map=FONDO_NIVEL, labels={"valor": "%", "fila": "", "prioridad": "Prioridad"})
    figura.update_traces(marker_line_color="white", marker_line_width=2, textfont_color="#1E1D1D")
    figura.update_layout(height=170, showlegend=False, margin=dict(l=0, r=0, t=0, b=0), separators=",.")
    figura.update_xaxes(visible=False, range=[0, 100])
    return figura


def linea_de_tiempo(dia, al_comprar, al_despachar):
    figura = go.Figure()
    figura.add_shape(type="line", x0=0, x1=PROMETIDO, y0=0, y1=0, line=dict(color="#D9D9D9", width=6))
    if dia > LIMITE:
        figura.add_shape(type="line", x0=LIMITE, x1=dia, y0=0, y1=0, line=dict(color="#CC0000", width=6))
    # El desplazamiento vertical de cada etiqueta evita que se monten las de días cercanos
    hitos = [(0, f"Día 0, la compra<br><b>al comprar: {al_comprar}</b>", COLOR_NIVEL[al_comprar], -40),
             (LIMITE, f"Día {LIMITE}, límite del vendedor", "#8A8F98", -85),
             (dia, f"<b>al despachar: {al_despachar}</b><br>Día {dia}, llega a la transportadora", COLOR_NIVEL[al_despachar], 40),
             (PROMETIDO, f"Día {PROMETIDO}, fecha prometida", "#1E1D1D", -40)]
    for x, texto, color, desplazamiento in hitos:
        figura.add_scatter(x=[x], y=[0], mode="markers", hoverinfo="skip",
                           marker=dict(size=18, color=color, line=dict(color="white", width=3)))
        figura.add_annotation(x=x, y=0, text=texto, showarrow=False, yshift=desplazamiento, font=dict(size=13))
    figura.update_layout(height=260, showlegend=False, margin=dict(l=60, r=60, t=10, b=10))
    figura.update_xaxes(visible=False, range=[-2, PROMETIDO + 2])
    figura.update_yaxes(visible=False, range=[-1, 1])
    return figura


ev = cargar_evaluacion()

st.title("Cómo ayuda el modelo en la logística", anchor=False)
pedidos_prueba = f"{ev['pedidos_prueba']:,}".replace(",", ".")
st.caption(f"Lo medimos con {pedidos_prueba} pedidos de junio a agosto de 2018, que los modelos no vieron al entrenar.")
momento = elegir_momento("momento_impacto")
recomendado = ev["recomendado"][momento]
curvas = ev["curva"][momento]

# ---------- 1. Más retrasos con el mismo equipo ----------
st.subheader("1. Cuántos retrasos encuentra el equipo", anchor=False)
with st.container(key="card_revisa", border=True):
    revisa = st.slider("Porcentaje de los pedidos que el equipo alcanza a revisar", 5, 50, 20, step=5, format="%d %%")
st.caption("Cada cuadro es un retraso, y los de color son los que el equipo alcanza a encontrar.")

tarjetas = [("Escogiendo al azar", revisa)] + [(nombre, round(curvas[nombre][revisa - 1])) for nombre in curvas]
for numero, (columna, (nombre, encontrados)) in enumerate(zip(st.columns(4), tarjetas), start=1):
    with columna.container(key=f"card_cuadros_{numero}", border=True, height="stretch"):
        st.metric(nombre, f"{encontrados} de cada 100",
                  None if numero == 1 else f"{encontrados / revisa:.1f} veces lo del azar".replace(".", ","))
        if nombre == recomendado:
            st.badge("Recomendado", icon=":material/star:", color="red")
        st.plotly_chart(cuadros(encontrados, COLORES.get(nombre, COLORES["Azar"])), key=f"cuadros_{numero}")
lectura(f"Si el equipo revisa el {revisa} % de los pedidos {MOMENTOS[momento].lower()} en el orden que da {EN_FRASE[recomendado]}, "
        f"encuentra {round(curvas[recomendado][revisa - 1])} de cada 100 retrasos, mientras que al azar encontraría {revisa}.")

# ---------- 2. Prioridades ----------
st.subheader("2. Cómo quedan repartidas las prioridades", anchor=False)
st.caption("Cada modelo reparte los pedidos en prioridad alta (rojo), media (amarillo) y baja (verde). "
           "La barra de arriba muestra los pedidos y la de abajo muestra los retrasos.")
prioridades = ev["prioridades"][momento]
for numero, (columna, nombre) in enumerate(zip(st.columns(3), prioridades), start=1):
    alta = prioridades[nombre]["alta"]
    with columna.container(key=f"card_prioridades_{numero}", border=True, height="stretch"):
        st.subheader(nombre, anchor=False)
        st.plotly_chart(barras_prioridad(prioridades[nombre]), key=f"prioridades_{numero}")
        lectura(f"En prioridad alta queda el {alta['% de los pedidos']:.0f} % de los pedidos, "
                f"que reúne el {alta['% de los retrasos']:.0f} % de los retrasos.")

for columna, nivel in zip(st.columns(3), NIVELES):
    tarde = prioridades[recomendado][nivel]["de cada 100, llegan tarde"]
    with columna:
        mostrar_prioridad(nivel, momento, f"Con {EN_FRASE[recomendado]}, de cada 100 pedidos en esta prioridad "
                                          f"llegan tarde {'menos de 1' if tarde < 1 else f'{tarde:.0f}'}.")

# ---------- 3. Un pedido de principio a fin ----------
st.subheader("3. Ejemplo de un pedido desde la compra hasta la entrega", anchor=False)
modelo_despacho = ev["recomendado"]["al_despachar"]
historia, tiempo = st.columns([1, 1.35])
with historia.container(key="card_historia", border=True, height="stretch"):
    st.write("Un cliente de Minas Gerais le compra artículos de cama y baño a un vendedor de São Paulo que está a 500 km, "
             f"y la página le promete el pedido en {PROMETIDO} días. El vendedor tiene hasta el día {LIMITE} para llevarlo "
             "a la transportadora, y puedes mover el día en que lo entrega para ver cómo cambia la prioridad.")
    dia = st.slider("Día en que el vendedor lo entrega", 1, 16, 8)
    al_comprar = prioridad("al_comprar", ev["recomendado"]["al_comprar"], EJEMPLO)
    al_despachar = prioridad("al_despachar", modelo_despacho, {
        **EJEMPLO, "dias_hasta_transportadora": dia, "dias_tarde_vs_limite_envio": dia - LIMITE,
        "dias_restantes_al_despachar": PROMETIDO - dia})
    atraso = dia - LIMITE
    lectura((f"El vendedor lo entregó {atraso} día{'s' if atraso > 1 else ''} después de su límite"
             if atraso > 0 else "El vendedor lo entregó a tiempo") +
            f", por lo que el modelo le da prioridad {al_despachar} en el despacho, cuando faltan {PROMETIDO - dia} días para la fecha prometida.")
with tiempo.container(key="card_tiempo", border=True, height="stretch"):
    st.subheader("Línea de tiempo del pedido", anchor=False)
    st.plotly_chart(linea_de_tiempo(dia, al_comprar, al_despachar))
