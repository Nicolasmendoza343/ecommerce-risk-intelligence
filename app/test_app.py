"""Prueba de la app sin servidor: los seis modelos, la evaluación, BigQuery y que cada página corra sin errores.

Uso: python app/test_app.py
Sin la llave gcp_json en los Secrets, conexion.py entra a BigQuery con las credenciales del entorno.
"""
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

import conexion

NIVELES = {"alta", "media", "baja"}
CLAVES = {"pedidos_prueba", "inicio_prueba", "recomendado", "curva", "pesos", "prioridades", "detalle"}
PAGINAS = ["inicio", "impacto", "regresion", "modelo_xgboost", "red_neuronal", "comparacion", "arquitectura"]
DE_MODELO = {"regresion", "modelo_xgboost", "red_neuronal"}
VISTAS = ["Llenar el pedido", "Ver la gráfica", "Cómo le fue"]

fallas = []

for momento in ("al_comprar", "al_despachar"):
    ejemplo = {columna: valores[0] for columna, valores in conexion.opciones(momento)["listas"].items()}
    for modelo in conexion.ARCHIVOS:
        nivel = conexion.prioridad(momento, modelo, ejemplo)
        print(f"{momento} · {modelo}: {nivel}")
        if nivel not in NIVELES:
            fallas.append(f"{momento} · {modelo} devolvió {nivel!r}")

faltan = CLAVES - set(conexion.cargar_evaluacion())
if faltan:
    fallas.append(f"evaluacion.json no trae {sorted(faltan)}")

pedidos = conexion.leer_gold("tablero_pedidos")
print(f"gold.tablero_pedidos: {len(pedidos)} pedidos")
if pedidos.empty:
    fallas.append("gold.tablero_pedidos llegó vacía")

# Cada página en los dos momentos; en las de modelo, además, las tres vistas y el formulario enviado.
for pagina in PAGINAS:
    for momento in ("al_comprar", "al_despachar"):
        app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=180)
        app.run()
        app.switch_page(f"paginas/{pagina}.py").run()
        if app.segmented_control:
            app.segmented_control[0].set_value(momento).run()
        for vista in VISTAS if pagina in DE_MODELO else [None]:
            if vista:
                app.segmented_control[1].set_value(vista).run()
            if vista == "Llenar el pedido":
                app.button[0].click().run()
            print(f"{pagina} · {momento}{f' · {vista}' if vista else ''}: {len(app.exception)} errores")
            fallas += [f"{pagina} · {momento} · {vista}: {e.value}" for e in app.exception]

for falla in fallas:
    print("FALLA |", falla)
sys.exit(1 if fallas else 0)
