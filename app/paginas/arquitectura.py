import streamlit as st

st.title("Arquitectura", anchor=False)

with st.container(key="card_arquitectura", border=True):
    st.subheader("De Kaggle a esta app", anchor=False)
    st.image("docs/arquitectura.png")

pipeline, esquema = st.columns(2)
with pipeline.container(key="card_pipeline", border=True, height="stretch"):
    st.subheader("Lo que hace GitHub Actions", anchor=False)
    st.image("docs/pipeline.png")
with esquema.container(key="card_esquema", border=True, height="stretch"):
    st.subheader("Las tablas de silver", anchor=False)
    st.image("docs/esquema.png")
