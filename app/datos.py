from pathlib import Path
import pandas as pd
import streamlit as st
from conexion import leer_gold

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

COORDENADAS = {
    "AC": (-9.97, -67.81), "AL": (-9.67, -35.74), "AM": (-3.12, -60.02), "AP": (0.03, -51.07),
    "BA": (-12.97, -38.50), "CE": (-3.73, -38.52), "DF": (-15.78, -47.93), "ES": (-20.32, -40.34),
    "GO": (-16.68, -49.25), "MA": (-2.53, -44.30), "MG": (-19.92, -43.94), "MS": (-20.47, -54.62),
    "MT": (-15.60, -56.10), "PA": (-1.46, -48.50), "PB": (-7.12, -34.86), "PE": (-8.05, -34.88),
    "PI": (-5.09, -42.80), "PR": (-25.43, -49.27), "RJ": (-22.91, -43.17), "RN": (-5.79, -35.21),
    "RO": (-8.76, -63.90), "RR": (2.82, -60.67), "RS": (-30.03, -51.23), "SC": (-27.60, -48.55),
    "SE": (-10.91, -37.07), "SP": (-23.55, -46.63), "TO": (-10.18, -48.33),
}

def nombre_estado(sigla):
    return f"{ESTADOS[sigla]} ({sigla})"

CATEGORIAS = {
    "agro_industria_e_comercio": "Agroindustria y comercio", "alimentos": "Alimentos",
    "alimentos_bebidas": "Alimentos y bebidas", "artes": "Artes", "artes_e_artesanato": "Artes y artesanías",
    "artigos_de_festas": "Artículos de fiesta", "artigos_de_natal": "Artículos de Navidad", "audio": "Audio",
    "automotivo": "Automotriz", "bebes": "Bebés", "bebidas": "Bebidas", "beleza_saude": "Belleza y salud",
    "brinquedos": "Juguetes", "cama_mesa_banho": "Cama, mesa y baño", "casa_conforto": "Confort para el hogar",
    "casa_conforto_2": "Confort para el hogar (2)", "casa_construcao": "Casa y construcción",
    "cds_dvds_musicais": "CDs y DVDs musicales", "cine_foto": "Cine y foto", "climatizacao": "Climatización",
    "consoles_games": "Consolas y videojuegos", "construcao_ferramentas_construcao": "Construcción: materiales",
    "construcao_ferramentas_ferramentas": "Construcción: herramientas",
    "construcao_ferramentas_iluminacao": "Construcción: iluminación",
    "construcao_ferramentas_jardim": "Construcción: jardín", "construcao_ferramentas_seguranca": "Construcción: seguridad",
    "cool_stuff": "Artículos originales", "dvds_blu_ray": "DVDs y Blu-ray", "eletrodomesticos": "Electrodomésticos",
    "eletrodomesticos_2": "Electrodomésticos (2)", "eletronicos": "Electrónicos",
    "eletroportateis": "Electrodomésticos portátiles", "esporte_lazer": "Deporte y ocio",
    "fashion_bolsas_e_acessorios": "Moda: bolsos y accesorios", "fashion_calcados": "Moda: calzado",
    "fashion_esporte": "Moda deportiva", "fashion_roupa_feminina": "Moda: ropa femenina",
    "fashion_roupa_infanto_juvenil": "Moda: ropa infantil y juvenil", "fashion_roupa_masculina": "Moda: ropa masculina",
    "fashion_underwear_e_moda_praia": "Moda: ropa interior y de playa", "ferramentas_jardim": "Herramientas de jardín",
    "flores": "Flores", "fraldas_higiene": "Pañales e higiene",
    "industria_comercio_e_negocios": "Industria, comercio y negocios", "informatica_acessorios": "Informática y accesorios",
    "instrumentos_musicais": "Instrumentos musicales", "la_cuisine": "Cocina gourmet",
    "livros_importados": "Libros importados", "livros_interesse_geral": "Libros de interés general",
    "livros_tecnicos": "Libros técnicos", "malas_acessorios": "Maletas y accesorios", "market_place": "Marketplace",
    "moveis_colchao_e_estofado": "Muebles: colchones y tapizados",
    "moveis_cozinha_area_de_servico_jantar_e_jardim": "Muebles de cocina, comedor y jardín",
    "moveis_decoracao": "Muebles y decoración", "moveis_escritorio": "Muebles de oficina",
    "moveis_quarto": "Muebles de dormitorio", "moveis_sala": "Muebles de sala", "musica": "Música",
    "papelaria": "Papelería", "pc_gamer": "PC gamer", "pcs": "Computadores", "perfumaria": "Perfumería",
    "pet_shop": "Mascotas", "portateis_casa_forno_e_cafe": "Portátiles de casa: horno y café",
    "portateis_cozinha_e_preparadores_de_alimentos": "Portátiles de cocina y procesadores de alimentos",
    "relogios_presentes": "Relojes y regalos", "seguros_e_servicos": "Seguros y servicios",
    "sin_categoria": "Sin categoría", "sinalizacao_e_seguranca": "Señalización y seguridad",
    "tablets_impressao_imagem": "Tablets, impresión e imagen", "telefonia": "Telefonía",
    "telefonia_fixa": "Telefonía fija", "utilidades_domesticas": "Utilidades domésticas",
}


def nombre_categoria(clave):
    return CATEGORIAS.get(clave, clave.replace("_", " ").capitalize())

@st.cache_data(ttl=86400, show_spinner="Cargando pedidos...")
def cargar_pedidos():
    if CSV_LOCAL.exists():
        # En tu computador: lee el archivo
        pedidos = pd.read_csv(CSV_LOCAL)
    else:
        # En internet: lee BigQuery con la llave de los Secrets
        pedidos = leer_gold("tablero_pedidos")

    pedidos["mes_compra"] = pd.to_datetime(pedidos["mes_compra"])
    return pedidos