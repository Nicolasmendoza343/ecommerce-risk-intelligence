import pandas as pd
import streamlit as st
import plotly.express as px

from conexion import cargar_evaluacion

ev = cargar_evaluacion()

# ---------- Título y selector ----------
st.title("Comparación de los modelos", anchor=False)
pedidos = f"{ev['pedidos_prueba']:,}".replace(",", ".")
fecha = pd.to_datetime(ev["inicio_prueba"]).strftime("%d/%m/%Y")
st.caption(f"Los tres modelos se probaron con {pedidos} pedidos nuevos, comprados desde el {fecha}.")

momento = st.segmented_control(
    "¿Cuándo se hace la predicción?",
    ["al_comprar", "al_despachar"],
    default="al_comprar",
    required=True,
    format_func={"al_comprar": "Al comprar", "al_despachar": "Al despachar"}.get)

# ---------- Resumen por modelo ----------
st.subheader("Retrasos que encuentra al revisar el 20 % de los pedidos", anchor=False)
modelos = ev["curva"][momento]
for numero, (columna, nombre) in enumerate(zip(st.columns(3), modelos), start=1):
    encontrados = modelos[nombre][19]
    with columna.container(key=f"card_modelo_{numero}", height="stretch"):
        st.metric(nombre, f"{encontrados:.0f} %", f"{encontrados - 20:.0f} puntos más que al azar")
        if nombre == ev["recomendado"][momento]:
            st.badge("Recomendado", icon=":material/star:", color="red")

if momento == "al_despachar":
    st.caption("XGBoost encontró un poco más en esta prueba, pero en la validación empató con la "
               "regresión logística. Es el candidato para la siguiente versión.")

# ---------- Tabla de métricas ----------
tabla = pd.DataFrame(ev["detalle"][momento])
with st.container(key="card_tabla"):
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
- **Exactitud balanceada:** el mismo criterio, pero justo con los dos tipos de pedidos. Otra vez, 0,5 es adivinar.
- **Recall:** de cada 100 pedidos que de verdad llegaron tarde, cuántos marcó el modelo.
- **Precisión:** de los pedidos que marcó, cuántos llegaron tarde de verdad. Sale baja porque casi todos los pedidos llegan a tiempo.
- **F1:** un solo número que mezcla recall y precisión.
- **AUC-PR:** parecida a la ROC-AUC, pero más exigente cuando los casos raros, como los retrasos, son pocos.
- **Pedidos marcados:** qué parte de los pedidos señala el modelo como riesgosos.
- **Exactitud:** el porcentaje de aciertos en total. Engaña, porque un modelo que dijera «nadie llega tarde» acertaría casi siempre.
""")

# Cada modelo tiene siempre el mismo color
COLORES = {
    "Regresión logística": "#CC0000",
    "XGBoost": "#7A0000",
    "Red neuronal": "#F29B9B",
    "Azar": "#6B7280",
}
LEYENDA = dict(orientation="h", y=1.12, x=0, title=None, entrywidth=150)

# ---------- Barras ----------
fig = px.bar(
    largo, x="métrica", y="valor", color="modelo",
    barmode="group", text_auto=".2f",
    color_discrete_map=COLORES)
fig.update_layout(legend=LEYENDA, separators=",.")
fig.update_xaxes(title=None)
fig.update_yaxes(title=None, showticklabels=False)

with st.container(key="card_barras"):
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

with st.container(key="card_curva"):
    st.subheader("Cuántos retrasos encuentra cada modelo", anchor=False)
    st.caption("La línea punteada vertical marca el 20 % de los pedidos, el caso de las tarjetas de arriba.")
    st.plotly_chart(fig_lineas)