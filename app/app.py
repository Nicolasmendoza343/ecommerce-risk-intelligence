import streamlit as st

st.set_page_config(
    page_title="PrevIA",
    page_icon="app/assets/icono.svg",
    layout="wide",
)
st.logo("app/assets/logo.svg", size="large")

menu = st.navigation(
    [
        st.Page("paginas/inicio.py", title="Inicio", icon=":material/home:", default=True),
        st.Page("paginas/impacto.py", title="Impacto", icon=":material/trending_up:"),
        st.Page("paginas/regresion.py", title="Regresión logística", icon=":material/show_chart:"),
        st.Page("paginas/modelo_xgboost.py", title="XGBoost", icon=":material/account_tree:"),
        st.Page("paginas/red_neuronal.py", title="Red neuronal", icon=":material/hub:"),
        st.Page("paginas/comparacion.py", title="Comparación", icon=":material/leaderboard:"),
        st.Page("paginas/arquitectura.py", title="Arquitectura", icon=":material/schema:"),
    ],
    position="top",
)
menu.run()