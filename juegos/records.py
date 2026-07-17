import os
import json

CARPETA_RECORDS = "records"
ARCHIVO_RECORDS = os.path.join(CARPETA_RECORDS, "historial.json")

def inicializar_records():
    """Crea la carpeta records y el archivo JSON si no existen."""
    if not os.path.exists(CARPETA_RECORDS):
        os.makedirs(CARPETA_RECORDS)
    if not os.path.exists(ARCHIVO_RECORDS):
        datos_iniciales = {
            "vs_ia": {"jugador": 0, "ia": 0},
            "vs_2p": {"jugador_1": 0, "jugador_2": 0}
        }
        with open(ARCHIVO_RECORDS, "w") as f:
            json.dump(datos_iniciales, f, indent=4)

def obtener_records():
    """Lee y devuelve los récords actuales."""
    inicializar_records()
    try:
        with open(ARCHIVO_RECORDS, "r") as f:
            return json.load(f)
    except Exception:
        return {"vs_ia": {"jugador": 0, "ia": 0}, "vs_2p": {"jugador_1": 0, "jugador_2": 0}}

def registrar_victoria(modo, ganador):
    """Guarda una nueva victoria según el modo."""
    datos = obtener_records()
    if modo == "vs_ia":
        if ganador == "JUGADOR":
            datos["vs_ia"]["jugador"] += 1
        elif ganador == "IA":
            datos["vs_ia"]["ia"] += 1
    elif modo == "vs_2p":
        if ganador == "JUGADOR 1":
            datos["vs_2p"]["jugador_1"] += 1
        elif ganador == "JUGADOR 2":
            datos["vs_2p"]["jugador_2"] += 1
    
    with open(ARCHIVO_RECORDS, "w") as f:
        json.dump(datos, f, indent=4)