import os
import json
from datetime import datetime
from . import records
ARCHIVO_TXT = 'salidas/historial_partidas.txt'

def exportar_a_txt(ganador, modo):
    """
    Registra una partida finalizada en un archivo de texto con la fecha y hora exacta.
    """
    ahora = datetime.now()
    # Formato de fecha y hora: DD/MM/AAAA HH:MM:SS
    fecha_formateada = ahora.strftime("%d/%m/%Y %H:%M:%S")
    
    # Formatear el modo de juego para que sea legible
    modo_legible = "vs Inteligencia Artificial" if modo == "vs_ia" else "vs 2 Jugadores (Local)"
    
    # Obtener el estado actual de los récords globales para incluirlos en el reporte
    datos_globales = records.obtener_records()
    
    # Crear la línea de texto que se va a escribir
    linea_registro = (
        f"[{fecha_formateada}] | Modo: {modo_legible} | "
        f"GANADOR: {ganador}\n"
    )
    
    # Escribir en el archivo .txt (usando 'a' de append para que no borre lo anterior, sino que sume abajo)
    try:
        with open(ARCHIVO_TXT, "a", encoding="utf-8") as f:
            f.write(linea_registro)
        print(f"Partida exportada correctamente a {ARCHIVO_TXT}")
    except Exception as e:
        print(f"Error al escribir en el archivo TXT: {e}")

def generar_reporte_completo():
    """
    Genera un reporte completo con el resumen actual del JSON.
    """
    datos = records.obtener_records()
    ahora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    reporte = (
        f"=========================================\n"
        f"   REPORTE DE DUELO DE PENALES - FIFA    \n"
        f"   Generado el: {ahora}\n"
        f"=========================================\n\n"
        f"ESTADÍSTICAS GLOBALES:\n"
        f"-----------------------------------------\n"
        f"Modo Individual (vs IA):\n"
        f"  - Victorias Jugador: {datos['vs_ia']['jugador']}\n"
        f"  - Victorias IA: {datos['vs_ia']['ia']}\n\n"
        f"Modo Multijugador (1v1 Local):\n"
        f"  - Victorias Jugador 1: {datos['vs_2p']['jugador_1']}\n"
        f"  - Victorias Jugador 2: {datos['vs_2p']['jugador_2']}\n"
        f"=========================================\n"
    )
    
    try:
        with open("reporte_global.txt", "w", encoding="utf-8") as f:
            f.write(reporte)
        print("Reporte global generado con éxito.")
    except Exception as e:
        print(f"Error al generar reporte global: {e}")