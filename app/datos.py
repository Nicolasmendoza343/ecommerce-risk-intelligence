from pathlib import Path

import pandas as pd
import streamlit as st

PROYECTO = "portfolio-datasets-517504"
TABLA = f"{PROYECTO}.ecommerce_risk_intelligence_gold.tablero_pedidos"

# El CSV está al lado de la carpeta del proyecto, no adentro
CSV_LOCAL = Path(__file__).resolve().parents[2] / "tablero_pedidos.csv"

ESTADOS = {
    "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahía",
    "CE": "Ceará", "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás",
    "MA": "Maranhão", "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso",
    "PA": "Pará", "PB": "Paraíba", "PE": "Pernambuco", "PI": "Piauí", "PR": "Paraná",
    "RJ": "Río de Janeiro", "RN": "Río Grande del Norte", "RO": "Rondônia", "RR": "Roraima",
    "RS": "Río Grande del Sur", "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo",
    "TO": "Tocantins",
}


def nombre_estado(sigla):
    return f"{ESTADOS[sigla]} ({sigla})"

@st.cache_data(ttl=86400, show_spinner="Cargando pedidos...")
def cargar_pedidos():
    if CSV_LOCAL.exists():
        # En tu computador: lee el archivo
        pedidos = pd.read_csv(CSV_LOCAL)
    else:
        # En internet: lee BigQuery con la llave guardada en los Secrets
        from google.cloud import bigquery
        from google.oauth2 import service_account

        credenciales = service_account.Credentials.from_service_account_info(
            st.secrets["gcp_service_account"]
        )
        cliente = bigquery.Client(credentials=credenciales, project=PROYECTO)
        tope = bigquery.QueryJobConfig(maximum_bytes_billed=100_000_000)
        consulta = cliente.query(f"SELECT * FROM `{TABLA}`", job_config=tope)
        pedidos = consulta.to_dataframe(create_bqstorage_client=False)

    pedidos["mes_compra"] = pd.to_datetime(pedidos["mes_compra"])
    return pedidos