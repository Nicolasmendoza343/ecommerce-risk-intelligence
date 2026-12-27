"""Prueba de la app sin servidor: los seis modelos, la evaluación, BigQuery y que app.py corra sin errores.

Uso: python app/test_app.py
Sin la llave gcp_json en los Secrets, conexion.py entra a BigQuery con las credenciales del entorno.
"""
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

import conexion

NIVELES = {"alta", "media", "baja"}
CLAVES = {"pedidos_prueba", "inicio_prueba", "recomendado", "curva", "pesos", "prioridades", "detalle"}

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

app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=180)
app.run()
fallas += [f"app.py: {e.value}" for e in app.exception]

for falla in fallas:
    print("FALLA |", falla)
sys.exit(1 if fallas else 0)
