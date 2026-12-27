import streamlit as st

st.title("Arquitectura", anchor=False)

with st.container(key="card_arquitectura", border=True):
    st.subheader("De Kaggle a esta app", anchor=False)
    st.caption("Los datos salen de Kaggle, pasan por las tres capas de BigQuery y de ahí llegan al notebook, "
               "que entrena los modelos, y a esta app.")
    st.image("docs/arquitectura.png")

pipeline, esquema = st.columns(2)
with pipeline.container(key="card_pipeline", border=True, height="stretch"):
    st.subheader("Lo que hace GitHub Actions", anchor=False)
    st.caption("Qué se revisa en cada pull request y qué se ejecuta cuando el cambio llega a main.")
    st.image("docs/pipeline.png")
with esquema.container(key="card_esquema", border=True, height="stretch"):
    st.subheader("Las tablas de silver", anchor=False)
    st.caption("Las siete tablas limpias, sus columnas y cómo se relacionan entre sí.")
    st.image("docs/esquema.png")
