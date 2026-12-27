import plotly.graph_objects as go
import streamlit as st

from conexion import cargar_evaluacion, cargar_modelo, nivel, opciones, puntajes
from datos import COLORES, distancias_tipicas, nombre_estado, nombre_categoria

PAGOS = {"credit_card": "Tarjeta de crédito", "boleto": "Boleto", "voucher": "Cupón", "debit_card": "Tarjeta débito"}
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

MOMENTOS = {"al_comprar": "Al comprar", "al_despachar": "Al despachar"}
QUE_SABE = {
    "al_comprar": "El día de la compra el modelo solo conoce de dónde sale el pedido, a dónde va, qué se compró y el plazo que se prometió.",
    "al_despachar": "En el despacho el modelo también conoce cuándo se aprobó el pago y qué día el vendedor entregó el pedido a la transportadora.",
}
# Cómo se nombra cada modelo dentro de una frase
EN_FRASE = {"Regresión logística": "la regresión logística", "XGBoost": "XGBoost", "Red neuronal": "la red neuronal"}

# Pedido de partida de la gráfica mientras no se haya calculado uno con el formulario
PEDIDO_TIPICO = {"estado_cliente": "SP", "estado_vendedor": "SP", "categoria": "cama_mesa_banho",
                 "tipo_pago": "credit_card", "dia_semana": 1}


def decimal(numero, cifras=2):
    return f"{numero:.{cifras}f}".replace(".", ",")


def lectura(texto):
    """La frase que explica lo que muestra una gráfica o una cifra."""
    st.write(f":material/lightbulb: {texto}")


def elegir_momento(key):
    momento = st.segmented_control(
        "¿Cuándo se hace la predicción?", list(MOMENTOS), default="al_comprar", required=True,
        format_func=MOMENTOS.get, key=key)
    st.caption(QUE_SABE[momento])
    return momento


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
            "Distancia entre ambos (km)", min_value=0.0, value=None, placeholder="La típica entre los dos estados",
            help="Es la línea recta entre el vendedor y el cliente, y si la dejas vacía se usa la distancia típica entre esos dos estados.")

        st.subheader("¿Qué se compró y en cuánto plazo?")
        col4, col5 = st.columns(2)
        categoria = col4.selectbox(
            "Categoría", listas["categoria"], index=listas["categoria"].index("cama_mesa_banho"), format_func=nombre_categoria)
        plazo_prometido_dias = col5.number_input(
            "Plazo prometido (días)", min_value=1, max_value=200,
            value=int(tipicos["plazo_prometido_dias"]), step=1)

        if momento == "al_despachar":
            st.subheader("¿Cómo va el despacho?")
            col6, col7 = st.columns(2)
            entrega = col6.number_input(
                "Día en que el vendedor lo entregó a la transportadora", min_value=0, max_value=60,
                value=round(tipicos["dias_hasta_transportadora"]), step=1, help="Días contados desde la compra.")
            limite = col7.number_input(
                "Día límite que tenía el vendedor", min_value=0, max_value=60,
                value=round(tipicos["dias_hasta_transportadora"] - tipicos["dias_tarde_vs_limite_envio"]), step=1)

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
            if momento == "al_despachar":
                horas_aprobacion = c1.number_input("Horas hasta que se aprobó el pago", min_value=0.0,
                                                   value=float(tipicos["horas_aprobacion"]))
        enviar = st.form_submit_button("Calcular prioridad", type="primary")

    if not enviar:
        return None

    if distancia_km is None:
        distancia_km = distancias_tipicas().get((estado_cliente, estado_vendedor), tipicos["distancia_km"])
        st.caption(f"Se usó la distancia típica entre {nombre_estado(estado_vendedor)} y "
                   f"{nombre_estado(estado_cliente)}: {distancia_km:,.0f} km.".replace(",", "."))

    pedido = {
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
    if momento == "al_despachar":
        pedido.update({
            "horas_aprobacion": horas_aprobacion,
            "dias_hasta_transportadora": entrega,
            "dias_tarde_vs_limite_envio": entrega - limite,
            "dias_restantes_al_despachar": plazo_prometido_dias - entrega,
        })
    # La gráfica parte del último pedido calculado en este momento
    st.session_state[f"ultimo_pedido_{momento}"] = pedido
    return pedido


ACCIONES = {
    "al_comprar": {"alta": "Confirma con el vendedor que lo despache dentro de su plazo.",
                   "media": "Revisa que el vendedor lo despache a tiempo.",
                   "baja": "Sigue el proceso normal."},
    "al_despachar": {"alta": "Apura a la transportadora y avísale al cliente.",
                     "media": "Síguelo de cerca hasta que se entregue.",
                     "baja": "Sigue el proceso normal."},
}
ICONOS = {"alta": ":material/warning:", "media": ":material/visibility:", "baja": ":material/check_circle:"}
CAJAS = {"alta": st.error, "media": st.warning, "baja": st.success}


def mostrar_prioridad(nivel, momento, detalle=""):
    CAJAS[nivel](f"**Prioridad {nivel}.** {ACCIONES[momento][nivel]}\n\n{detalle}", icon=ICONOS[nivel])


def tarjeta_modelo(texto):
    with st.container(key="card_modelo", border=True):
        st.subheader("¿Qué es y cómo funciona?")
        st.write(texto)


def calcular(momento, modelo, pedido):
    """La prioridad del pedido con el modelo de la página, y lo que dicen los otros dos."""
    m = cargar_modelo(momento, modelo)
    puntaje = puntajes(momento, modelo, [pedido])[0]
    a, b = [o for o in EN_FRASE if o != modelo]
    dice = {o: nivel(momento, o, puntajes(momento, o, [pedido])[0]) for o in (a, b)}
    mostrar_prioridad(nivel(momento, modelo, puntaje), momento,
                      f"El pedido tiene un puntaje de {decimal(puntaje)} y la prioridad alta empieza en {decimal(m['limite_alta'])}. "
                      f"Con los mismos datos, {EN_FRASE[a]} le da prioridad {dice[a]} y {EN_FRASE[b]} le da prioridad {dice[b]}.")


def ver_grafica(momento, modelo):
    m = cargar_modelo(momento, modelo)
    tipicos = opciones(momento)["tipicos"]
    par = (PEDIDO_TIPICO["estado_cliente"], PEDIDO_TIPICO["estado_vendedor"])
    pedido = {**tipicos, **PEDIDO_TIPICO, "distancia_km": distancias_tipicas().get(par, tipicos["distancia_km"]),
              **st.session_state.get(f"ultimo_pedido_{momento}", {})}
    origen = f"de {nombre_estado(pedido['estado_vendedor'])} a {nombre_estado(pedido['estado_cliente'])}"

    grafica, controles = st.columns([1.7, 1])
    caja = controles.container(key="card_controles", border=True, height="stretch")
    with caja:
        st.caption(f"La línea muestra el puntaje que le da el modelo a un pedido {origen} según el plazo y el punto es tu pedido, "
                   "así que puedes mover los datos para ver cómo cambia su prioridad.")
        distancia = st.slider("Distancia (km)", 0, 3000, min(round(pedido["distancia_km"]), 3000), step=50)
        plazo = st.slider("Plazo prometido (días)", 5, 60, min(max(int(pedido["plazo_prometido_dias"]), 5), 60))
        if momento == "al_despachar":
            limite = round(pedido["dias_hasta_transportadora"] - pedido["dias_tarde_vs_limite_envio"])
            entrega = st.slider(f"Día en que el vendedor lo entregó (su límite era el {limite})", 0, 30,
                                min(round(pedido["dias_hasta_transportadora"]), 30))

    plazos = list(range(5, 61))
    filas = []
    for dias in plazos:
        fila = {**pedido, "distancia_km": distancia, "plazo_prometido_dias": dias}
        if momento == "al_despachar":
            fila.update({"dias_hasta_transportadora": entrega, "dias_tarde_vs_limite_envio": entrega - limite,
                         "dias_restantes_al_despachar": dias - entrega})
        filas.append(fila)
    linea = puntajes(momento, modelo, filas)
    tuyo = linea[plazos.index(plazo)]
    nivel_tuyo = nivel(momento, modelo, tuyo)
    media, alta = m["limite_media"], m["limite_alta"]

    figura = go.Figure()
    for desde, hasta, fondo, nombre in [(0, media, "#E8F7EE", "baja"), (media, alta, "#FFF6DB", "media"), (alta, 1, "#FFE5E5", "alta")]:
        figura.add_hrect(y0=desde, y1=hasta, fillcolor=fondo, line_width=0, layer="below",
                         annotation_text=nombre, annotation_position="right")
    figura.add_scatter(x=plazos, y=linea, mode="lines", line=dict(color=COLORES[modelo], width=3, shape="spline"),
                       hovertemplate="Plazo de %{x} días<br>Puntaje %{y:.2f}<extra></extra>")
    figura.add_scatter(x=[plazo], y=[tuyo], mode="markers", hovertemplate="Tu pedido<br>Puntaje %{y:.2f}<extra></extra>",
                       marker=dict(size=16, color={"alta": "#CC0000", "media": "#E0A100", "baja": "#1E8E4E"}[nivel_tuyo],
                                   line=dict(color="white", width=3)))
    figura.update_layout(showlegend=False, height=360, separators=",.", margin=dict(l=10, r=50, t=10, b=10))
    figura.update_xaxes(title="Plazo prometido (días)", showgrid=False)
    figura.update_yaxes(title="Puntaje", range=[0, 1])

    with grafica.container(key="card_grafica", border=True, height="stretch"):
        st.subheader("Cómo cambia el riesgo con el plazo")
        st.plotly_chart(figura)

    niveles = [nivel(momento, modelo, p) for p in linea]
    texto = f"Con {plazo} días de plazo el pedido tiene un puntaje de {decimal(tuyo)} y queda en prioridad **{nivel_tuyo}**"
    if nivel_tuyo != "baja":
        texto += (f", y para que quedara en baja la tienda tendría que prometerlo en {plazos[niveles.index('baja')]} días o más."
                  if "baja" in niveles else f", y aunque la tienda lo prometiera en {plazos[-1]} días no quedaría en baja.")
    else:
        no_baja = [d for d, n in zip(plazos, niveles) if n != "baja"]
        texto += (f", aunque si la tienda lo prometiera en {no_baja[-1]} días o menos ya no quedaría en baja."
                  if no_baja else f", y se mantiene ahí con cualquier plazo entre {plazos[0]} y {plazos[-1]} días.")
    with caja:
        lectura(texto)


def como_le_fue(momento, modelo):
    ev = cargar_evaluacion()
    curva, detalle = ev["curva"][momento], ev["detalle"][momento][modelo]
    otros = [o for o in curva if o != modelo]

    with st.container(key="card_le_fue", border=True):
        st.subheader("Cómo le fue")
        revisa = st.slider(f"Porcentaje de los pedidos que el equipo revisa {MOMENTOS[momento].lower()}",
                           5, 50, 20, step=5, format="%d %%")
        texto = (f"Cuando se revisa el {revisa} % de los pedidos, {EN_FRASE[modelo]} encuentra "
                 f"**{curva[modelo][revisa - 1]:.0f} de cada 100** retrasos, mientras que al azar se encontrarían {revisa}. "
                 f"En ese mismo porcentaje {EN_FRASE[otros[0]]} encuentra {curva[otros[0]][revisa - 1]:.0f} "
                 f"y {EN_FRASE[otros[1]]} encuentra {curva[otros[1]][revisa - 1]:.0f}.")
        if ev["recomendado"][momento] == modelo:
            texto += " Es el modelo recomendado porque en la validación los tres quedaron casi parejos y este es el más sencillo."
        lectura(texto)
        c1, c2, c3 = st.columns(3)
        c1.metric("ROC-AUC", decimal(detalle["ROC-AUC"], 3))
        c2.metric("AUC-PR", decimal(detalle["AUC-PR"], 3))
        c3.metric("Recall", decimal(detalle["recall"], 3))


def vistas_modelo(momento, modelo):
    """Lo que va debajo de «¿Qué es y cómo funciona?» en la página de cada modelo."""
    if cargar_evaluacion()["recomendado"][momento] == modelo:
        st.badge(f"Recomendado {MOMENTOS[momento].lower()}", icon=":material/star:", color="red")
    vista = st.segmented_control("Vista", ["Llenar el pedido", "Ver la gráfica", "Cómo le fue"],
                                 default="Llenar el pedido", required=True, label_visibility="collapsed",
                                 key=f"vista_{modelo}")
    if vista == "Llenar el pedido":
        pedido = formulario_pedido(momento)
        if pedido:
            calcular(momento, modelo, pedido)
    elif vista == "Ver la gráfica":
        ver_grafica(momento, modelo)
    else:
        como_le_fue(momento, modelo)
