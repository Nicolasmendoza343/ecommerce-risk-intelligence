import pandas as pd
import streamlit as st
import plotly.express as px

from conexion import cargar_evaluacion
from datos import COLORES, ESTADOS, nombre_categoria
from formulario import elegir_momento, lectura

ev = cargar_evaluacion()

# ---------- Título y selector ----------
st.title("Comparación de los modelos", anchor=False)
pedidos = f"{ev['pedidos_prueba']:,}".replace(",", ".")
fecha = pd.to_datetime(ev["inicio_prueba"]).strftime("%d/%m/%Y")
st.caption(f"Los tres modelos se probaron con {pedidos} pedidos nuevos, comprados desde el {fecha}.")

momento = elegir_momento("momento_comparacion")

# ---------- Resumen por modelo ----------
st.subheader("Retrasos que encuentra al revisar el 20 % de los pedidos", anchor=False)
modelos = ev["curva"][momento]
for numero, (columna, nombre) in enumerate(zip(st.columns(3), modelos), start=1):
    encontrados = modelos[nombre][19]
    with columna.container(key=f"card_modelo_{numero}", border=True, height="stretch"):
        st.metric(nombre, f"{encontrados:.0f} %", f"{encontrados - 20:.0f} puntos más que al azar")
        if nombre == ev["recomendado"][momento]:
            st.badge("Recomendado", icon=":material/star:", color="red")

if momento == "al_despachar":
    st.caption("XGBoost encontró un poco más en esta prueba, pero en la validación empató con la "
               "regresión logística. Es el candidato para la siguiente versión.")

# ---------- Tabla de métricas ----------
tabla = pd.DataFrame(ev["detalle"][momento])
with st.container(key="card_tabla", border=True):
    st.subheader("Todas las métricas", anchor=False)
    st.dataframe(tabla.style.format("{:.3f}", decimal=","),
                 column_config={"_index": st.column_config.Column(width="medium")})
# Escogemos las métricas que queremos mostrar en el gráfico
principales = ["ROC-AUC", "AUC-PR", "F1", "exactitud balanceada"]
largo = (tabla.loc[principales]
        .reset_index(names="métrica")
        .melt(id_vars="métrica", var_name="modelo", value_name="valor"))

with st.container(key="glosario").expander("**¿Qué significa cada métrica?**", icon=":material/help:"):
    st.markdown("""
- **ROC-AUC:** qué tan bien separa los pedidos que llegan tarde de los que no. 0,5 es lo mismo que adivinar y 1 es perfecto.
- **Exactitud balanceada:** el promedio entre el recall de los pedidos que llegan tarde y el de los que llegan a tiempo. Otra vez, 0,5 es adivinar.
- **Recall:** de cada 100 pedidos que de verdad llegaron tarde, cuántos marcó el modelo.
- **Precisión:** de los pedidos que marcó, cuántos llegaron tarde de verdad. Sale baja porque casi todos los pedidos llegan a tiempo.
- **F1:** un solo número que mezcla recall y precisión.
- **AUC-PR:** parecida a la ROC-AUC, pero más exigente cuando los casos raros, como los retrasos, son pocos.
- **Pedidos marcados:** qué parte de los pedidos señala el modelo como riesgosos.
- **Exactitud:** el porcentaje de aciertos en total. Engaña, porque un modelo que dijera «nadie llega tarde» acertaría casi siempre.
""")

LEYENDA = dict(orientation="h", y=1.12, x=0, title=None, entrywidth=150)

# ---------- Barras ----------
fig = px.bar(
    largo, x="métrica", y="valor", color="modelo",
    barmode="group", text_auto=".2f",
    color_discrete_map=COLORES)
fig.update_layout(legend=LEYENDA, separators=",.")
fig.update_xaxes(title=None)
fig.update_yaxes(title=None, showticklabels=False)

with st.container(key="card_barras", border=True):
    st.subheader("Métricas principales", anchor=False)
    st.caption("Entre más alta la barra, mejor.")
    st.plotly_chart(fig)

# ---------- Curva ----------
curva = pd.DataFrame(ev["curva"][momento])
curva.index = range(1, 101)
curva["Azar"] = curva.index

largo_curva = (curva.reset_index(names="revisado")
               .melt(id_vars="revisado", var_name="modelo", value_name="encontrados"))

fig_lineas = px.line(
    largo_curva, x="revisado", y="encontrados", color="modelo",
    color_discrete_map=COLORES)
fig_lineas.update_traces(line=dict(width=3))
fig_lineas.update_traces(line=dict(dash="dash", width=2), selector=dict(name="Azar"))
fig_lineas.add_vline(x=20, line_dash="dot", line_color="#6B7280")
fig_lineas.update_layout(legend=LEYENDA)
fig_lineas.update_xaxes(title="% de los pedidos que se revisan", range=[0, 100])
fig_lineas.update_yaxes(title="% de los retrasos que se encuentran", range=[0, 100])

en_20 = [curva[nombre][20] for nombre in modelos]

# ---------- Pesos ----------
# Nombre legible de cada columna que sale de la preparación, como estado_cliente_RJ o categoria_audio
NOMBRES_PESO = {"distancia_km": "Distancia", "mismo_estado_False": "Vendedor y cliente en estados distintos",
                "dias_tarde_vs_limite_envio": "Días tarde frente al límite de envío",
                "dias_restantes_al_despachar": "Días que quedan al despachar"}
PREFIJOS = {"estado_cliente_": "Cliente en ", "estado_vendedor_": "Vendedor en ", "categoria_": "Categoría: "}

def nombre_peso(columna):
    for prefijo, texto in PREFIJOS.items():
        if columna.startswith(prefijo):
            valor = columna.removeprefix(prefijo)
            return texto + (ESTADOS.get(valor) or nombre_categoria(valor))
    return NOMBRES_PESO.get(columna, columna)

pesos = pd.DataFrame(ev["pesos"][momento].items(), columns=["columna", "peso"]).sort_values("peso")
pesos["dato"] = pesos["columna"].map(nombre_peso)
fig_pesos = px.bar(pesos, x="peso", y="dato", orientation="h", text_auto=".2f",
                   color_discrete_sequence=[COLORES["Regresión logística"]], labels={"peso": "Peso", "dato": ""})
fig_pesos.update_layout(separators=",.")
fig_pesos.update_xaxes(visible=False)

con_estado = pesos["columna"].str.startswith(("estado_", "mismo_estado")).sum()

izquierda, derecha = st.columns(2)
with izquierda.container(key="card_curva", border=True, height="stretch"):
    st.subheader("Cuántos retrasos encuentra cada modelo", anchor=False)
    st.caption("La línea punteada vertical marca el 20 % de los pedidos, el caso de las tarjetas de arriba.")
    st.plotly_chart(fig_lineas)
    lectura(f"Revisando el 20 % de los pedidos, los tres encuentran entre {min(en_20):.0f} y {max(en_20):.0f} "
            "de cada 100 retrasos, y al azar serían 20.")
with derecha.container(key="card_pesos", border=True, height="stretch"):
    st.subheader("Qué datos suben el riesgo", anchor=False)
    st.caption("Los diez pesos más grandes de la regresión logística.")
    st.plotly_chart(fig_pesos)
    lectura(f"El dato que más sube el riesgo es «{pesos['dato'].iloc[-1]}». De los diez pesos más grandes, {con_estado} "
            "tienen que ver con el estado del cliente o del vendedor, así que el lugar pesa más que el producto o la forma de pago.")