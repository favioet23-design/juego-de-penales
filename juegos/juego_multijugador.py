import pygame
import sys
from . import records
from . import equipos
from . import exportador
# Colores del escenario
CELESTE_CIELO = (135, 206, 235) 
VERDE_PASTO = (50, 120, 50)
VERDE_HORIZONTE = (35, 90, 35)  
BLANCO = (255, 255, 255)
NEGRO = (20, 20, 20)
CELESTE_BRILLO = (173, 216, 230)
AMARILLO_PORTERO = (253, 224, 71) 
PIEL_PORTERO = (247, 202, 172)     
NEGRO_SHORTS = (30, 30, 30)
PELO_MARRON = (60, 35, 20)        
ROJO_GUANTES = (220, 30, 30)      
GRIS_CUADRO = (100, 100, 100)
VERDE_GOL = (46, 204, 113)
ROJO_FALLO = (231, 76, 60)
AZUL_MARIN_TEXTO = (15, 32, 67)     
TURNO_PATEAR_TEXTO = (30, 30, 30)   
TURNO_ATAJAR_TEXTO = (180, 20, 20)  

PAISES = ["ARGENTINA", "BRASIL", "ESPAÑA", "MÉXICO", "FRANCIA", "ALEMANIA", "ITALIA", "PORTUGAL"]

class ObjetivoInteractivo:
    def __init__(self, x, y, numero, fuente):
        self.x = x
        self.y = y
        self.numero = numero
        self.ancho = 75
        self.alto = 75
        self.rect = pygame.Rect(self.x - self.ancho//2, self.y - self.alto//2, self.ancho, self.alto)
        self.fuente = fuente

    def dibujar(self, superficie):
        pygame.draw.rect(superficie, CELESTE_BRILLO, self.rect, 0, 12)
        pygame.draw.rect(superficie, BLANCO, self.rect, 3, 12)
        texto = self.fuente.render(str(self.numero), True, NEGRO)
        rect_texto = texto.get_rect(center=(self.x, self.y))
        superficie.blit(texto, rect_texto)

def pantalla_seleccion_pais(pantalla, titulo_selector, excluir_pais=None):
    """Muestra una pantalla para que un jugador elija su selección nacional."""
    ANCHO, ALTO = pantalla.get_size()
    fuente_titulo = pygame.font.Font(None, 50)
    fuente_pais = pygame.font.Font(None, 35)
    
    reloj = pygame.time.Clock()
    seleccionando = True
    pais_elegido = None

    botones = []
    ancho_btn, alto_btn = 260, 60
    margen_x, margen_y = 60, 30
    inicio_x = (ANCHO - (ancho_btn * 2 + margen_x)) // 2
    inicio_y = 180

    # Filtrar los países si hay alguno excluido (para que J2 no elija el mismo de J1)
    paises_filtrados = [p for p in equipos.obtener_paises() if p != excluir_pais]

    for idx, pais in enumerate(paises_filtrados):
        col = idx % 2
        fila = idx // 2
        x = inicio_x + col * (ancho_btn + margen_x)
        y = inicio_y + fila * (alto_btn + margen_y)
        rect = pygame.Rect(x, y, ancho_btn, alto_btn)
        botones.append((rect, pais))

    while seleccionando:
        pantalla.fill((15, 32, 67))
        mouse_pos = pygame.mouse.get_pos()

        txt_titulo = fuente_titulo.render(titulo_selector, True, BLANCO)
        pantalla.blit(txt_titulo, (txt_titulo.get_rect(center=(ANCHO//2, 80))))

        for rect, pais in botones:
            col_b = (60, 120, 220) if rect.collidepoint(mouse_pos) else (40, 80, 150)
            pygame.draw.rect(pantalla, col_b, rect, 0, 10)
            pygame.draw.rect(pantalla, BLANCO, rect, 2, 10)
            
            txt_pais = fuente_pais.render(pais, True, BLANCO)
            pantalla.blit(txt_pais, (txt_pais.get_rect(center=rect.center)))

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                for rect, pais in botones:
                    if rect.collidepoint(mouse_pos):
                        pais_elegido = pais
                        seleccionando = False

        pygame.display.flip()
        reloj.tick(60)
        
    return pais_elegido

def iniciar_juego(pantalla):
    ANCHO, ALTO = pantalla.get_size()
    
    # Selección para ambos jugadores
    pais_j1 = pantalla_seleccion_pais(pantalla, "JUGADOR 1: ELIGE SELECCIÓN")
    pais_j2 = pantalla_seleccion_pais(pantalla, "JUGADOR 2: ELIGE SELECCIÓN", excluir_pais=pais_j1)

    fuente_marcador = pygame.font.Font(None, 35)
    fuente_estado = pygame.font.Font(None, 45)
    fuente_notificacion = pygame.font.Font(None, 32)

    objetivos = [
        ObjetivoInteractivo(180, 220, 1, fuente_marcador),
        ObjetivoInteractivo(ANCHO // 2, 220, 2, fuente_marcador),
        ObjetivoInteractivo(ANCHO - 180, 220, 3, fuente_marcador),
        ObjetivoInteractivo(180, 415, 4, fuente_marcador),
        ObjetivoInteractivo(ANCHO - 180, 415, 5, fuente_marcador)
    ]

    goles_j1 = 0  
    goles_j2 = 0       
    rol_actual = "PATEAR"
    historial_resultado = f"¡Inicia la tanda! {pais_j1} (J1) patea primero en secreto..."

    ronda_actual = 0
    tiros_restantes_j1 = 5
    tiros_restantes_j2 = 5
    muerte_subita = False
    ganador = None
    estado_juego = "JUGANDO"
    record_registrado = False

    historial_j1 = [None] * 5  
    historial_j2 = [None] * 5

    gol_j1_ms = None
    gol_j2_ms = None
    tiro_guardado_j1 = None 

    def verificar_tanda_fifa():
        nonlocal ganador, estado_juego, muerte_subita, tiros_restantes_j1, tiros_restantes_j2
        nonlocal historial_j1, historial_j2, gol_j1_ms, gol_j2_ms, record_registrado
        
        diferencia = goles_j1 - goles_j2
        
        if not muerte_subita:
            if diferencia > tiros_restantes_j2:
                ganador = "JUGADOR 1"
                estado_juego = "FIN"
            elif -diferencia > tiros_restantes_j1:
                ganador = "JUGADOR 2"
                estado_juego = "FIN"
            elif tiros_restantes_j1 == 0 and tiros_restantes_j2 == 0:
                if diferencia == 0:
                    muerte_subita = True
                    historial_j1 = [None]
                    historial_j2 = [None]
                    gol_j1_ms = None
                    gol_j2_ms = None
                else:
                    ganador = "JUGADOR 1" if diferencia > 0 else "JUGADOR 2"
                    estado_juego = "FIN"
        else:
            if gol_j1_ms is not None and gol_j2_ms is not None:
                if gol_j1_ms == "⚽" and gol_j2_ms == "❌":
                    ganador = "JUGADOR 1"
                    estado_juego = "FIN"
                elif gol_j1_ms == "❌" and gol_j2_ms == "⚽":
                    ganador = "JUGADOR 2"
                    estado_juego = "FIN"
                else:
                    historial_j1 = [None]
                    historial_j2 = [None]
                    gol_j1_ms = None
                    gol_j2_ms = None

        if estado_juego == "FIN" and not record_registrado:
            records.registrar_victoria("vs_2p", ganador)
            nombre_ganador = pais_j1 if ganador == "JUGADOR 1" else pais_j2
            exportador.exportar_a_txt(nombre_ganador, "vs_2p")
            record_registrado = True

    reloj = pygame.time.Clock()
    ejecutando = True

    while ejecutando:
        pygame.draw.rect(pantalla, CELESTE_CIELO, (0, 0, ANCHO, 300))
        pygame.draw.rect(pantalla, VERDE_PASTO, (0, 300, ANCHO, 300))
        pygame.draw.rect(pantalla, VERDE_HORIZONTE, (0, 296, ANCHO, 8))
        pygame.draw.line(pantalla, BLANCO, (0, 480), (ANCHO, 480), 4)

        # Arco
        X_IZQ, X_DER, Y_TOP, Y_BOT, GROSOR = 90, 710, 150, 480, 12
        pygame.draw.line(pantalla, BLANCO, (X_IZQ, Y_TOP), (X_IZQ, Y_BOT), GROSOR)
        pygame.draw.line(pantalla, BLANCO, (X_DER, Y_TOP), (X_DER, Y_BOT), GROSOR)
        pygame.draw.line(pantalla, BLANCO, (X_IZQ - GROSOR//2, Y_TOP), (X_DER + GROSOR//2, Y_TOP), GROSOR)

        # Portero
        centro_x, torso_y, torso_ancho, torso_alto = ANCHO // 2, 295, 50, 90
        pygame.draw.circle(pantalla, PIEL_PORTERO, (centro_x, torso_y - 20), 20)
        pygame.draw.arc(pantalla, PELO_MARRON, (centro_x - 20, torso_y - 40, 40, 30), 0, 3.1416, 8)
        pygame.draw.rect(pantalla, PELO_MARRON, (centro_x - 18, torso_y - 38, 36, 12), 0, 2)
        pygame.draw.rect(pantalla, AMARILLO_PORTERO, (centro_x - torso_ancho//2, torso_y, torso_ancho, torso_alto), 0, 4)
        pygame.draw.line(pantalla, AMARILLO_PORTERO, (centro_x - torso_ancho//2, torso_y + 20), (centro_x - torso_ancho//2 - 35, torso_y + 5), 12)
        pygame.draw.circle(pantalla, ROJO_GUANTES, (centro_x - torso_ancho//2 - 35, torso_y + 5), 11)
        pygame.draw.line(pantalla, AMARILLO_PORTERO, (centro_x + torso_ancho//2, torso_y + 20), (centro_x + torso_ancho//2 + 35, torso_y + 5), 12)
        pygame.draw.circle(pantalla, ROJO_GUANTES, (centro_x + torso_ancho//2 + 35, torso_y + 5), 11)
        piernas_y = torso_y + torso_alto
        pygame.draw.rect(pantalla, NEGRO_SHORTS, (centro_x - torso_ancho//2, piernas_y, torso_ancho, 20))
        pygame.draw.rect(pantalla, AMARILLO_PORTERO, (centro_x - 18, piernas_y + 20, 12, 35))
        pygame.draw.rect(pantalla, NEGRO, (centro_x - 22, piernas_y + 50, 16, 10), 0, 2)
        pygame.draw.rect(pantalla, AMARILLO_PORTERO, (centro_x + 6, piernas_y + 20, 12, 35))
        pygame.draw.rect(pantalla, NEGRO, (centro_x + 6, piernas_y + 50, 16, 10), 0, 2)

        pygame.draw.circle(pantalla, BLANCO, (ANCHO // 2, 530), 20)

        if estado_juego == "JUGANDO":
            for obj in objetivos:
                obj.dibujar(pantalla)

        # HUD
        texto_tu = fuente_marcador.render(f"{pais_j1[:3]}:", True, AZUL_MARIN_TEXTO)
        texto_ia = fuente_marcador.render(f"{pais_j2[:3]}:", True, AZUL_MARIN_TEXTO)
        pantalla.blit(texto_tu, (15, 20))
        pantalla.blit(texto_ia, (15, 55))

        for i in range(len(historial_j1)):
            col_c = GRIS_CUADRO
            if historial_j1[i] == "⚽": col_c = VERDE_GOL
            elif historial_j1[i] == "❌": col_c = ROJO_FALLO
            pygame.draw.rect(pantalla, col_c, (90 + (i * 35), 22, 28, 24), 0, 4)
            pygame.draw.rect(pantalla, BLANCO, (90 + (i * 35), 22, 28, 24), 2, 4)

        for i in range(len(historial_j2)):
            col_c = GRIS_CUADRO
            if historial_j2[i] == "⚽": col_c = VERDE_GOL
            elif historial_j2[i] == "❌": col_c = ROJO_FALLO
            pygame.draw.rect(pantalla, col_c, (90 + (i * 35), 57, 28, 24), 0, 4)
            pygame.draw.rect(pantalla, BLANCO, (90 + (i * 35), 57, 28, 24), 2, 4)

        if muerte_subita:
            texto_fase = fuente_estado.render("¡MUERTE SÚBITA!", True, TURNO_ATAJAR_TEXTO)
        else:
            texto_fase = fuente_estado.render(f"PENALES: {ronda_actual + 1} / 5", True, AZUL_MARIN_TEXTO)
        pantalla.blit(texto_fase, (450, 20))

        # Indicador de turno de cada jugador usando sus nombres de país
        if rol_actual == "PATEAR":
            cartel_rol = f"TURNO: {pais_j1} PATEA"
            color_cartel = TURNO_PATEAR_TEXTO
        elif rol_actual == "PATEAR_REGISTRADO":
            cartel_rol = f"TURNO: {pais_j2} ELIGE ATAJAR"
            color_cartel = TURNO_ATAJAR_TEXTO
        elif rol_actual == "ATAJAR":
            cartel_rol = f"TURNO: {pais_j1} ELIGE ATAJAR"
            color_cartel = TURNO_ATAJAR_TEXTO
        elif rol_actual == "ATAJAR_REGISTRADO":
            cartel_rol = f"TURNO: {pais_j2} PATEA"
            color_cartel = TURNO_PATEAR_TEXTO

        texto_rol = fuente_marcador.render(cartel_rol, True, color_cartel)
        pantalla.blit(texto_rol, (450, 58))

        texto_goles_total = fuente_notificacion.render(f"Marcador: {goles_j1} - {goles_j2}", True, AZUL_MARIN_TEXTO)
        pantalla.blit(texto_goles_total, (15, 90))

        if estado_juego == "FIN":
            pygame.draw.rect(pantalla, (20, 20, 20), (150, 180, 500, 240), 0, 15)
            pygame.draw.rect(pantalla, BLANCO, (150, 180, 500, 240), 4, 15)
            
            nombre_ganador = pais_j1 if ganador == "JUGADOR 1" else pais_j2
            msg_titulo = "¡TANDA TERMINADA!"
            msg_ganador = f"🏆 GANADOR: {nombre_ganador}"
            msg_reiniciar = "Presiona [ R ] para volver a jugar"
            msg_menu = "Presiona [ M ] para volver al menú"
            
            txt_t = fuente_estado.render(msg_titulo, True, BLANCO)
            txt_g = fuente_estado.render(msg_ganador, True, AMARILLO_PORTERO)
            txt_r = fuente_notificacion.render(msg_reiniciar, True, CELESTE_BRILLO)
            txt_m = fuente_notificacion.render(msg_menu, True, BLANCO)
            
            pantalla.blit(txt_t, (txt_t.get_rect(center=(400, 220))))
            pantalla.blit(txt_g, (txt_g.get_rect(center=(400, 270))))
            pantalla.blit(txt_r, (txt_r.get_rect(center=(400, 330))))
            pantalla.blit(txt_m, (txt_m.get_rect(center=(400, 375))))

        pygame.draw.rect(pantalla, (15, 15, 15), (20, ALTO - 55, 760, 40), 0, 8)
        texto_notif = fuente_notificacion.render(f"⚽ {historial_resultado}", True, BLANCO)
        pantalla.blit(texto_notif, (35, ALTO - 47))

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif evento.type == pygame.KEYDOWN:
                if estado_juego == "FIN":
                    if evento.key == pygame.K_r:
                        # Reiniciamos las elecciones de países para J1 y J2
                        pais_j1 = pantalla_seleccion_pais(pantalla, "JUGADOR 1: ELIGE SELECCIÓN")
                        pais_j2 = pantalla_seleccion_pais(pantalla, "JUGADOR 2: ELIGE SELECCIÓN", excluir_pais=pais_j1)
                        
                        goles_j1, goles_j2 = 0, 0
                        rol_actual = "PATEAR"
                        historial_resultado = f"¡Nueva tanda! {pais_j1} (J1) patea..."
                        ronda_actual = 0
                        tiros_restantes_j1 = 5
                        tiros_restantes_j2 = 5
                        muerte_subita = False
                        ganador = None
                        historial_j1 = [None] * 5
                        historial_j2 = [None] * 5
                        estado_juego = "JUGANDO"
                        record_registrado = False
                        tiro_guardado_j1 = None
                    elif evento.key == pygame.K_m:
                        ejecutando = False

            elif evento.type == pygame.MOUSEBUTTONDOWN and estado_juego == "JUGANDO":
                if evento.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    for obj in objetivos:
                        if obj.rect.collidepoint(mouse_pos):
                            idx = 0 if muerte_subita else ronda_actual

                            if rol_actual == "PATEAR":
                                tiro_guardado_j1 = obj.numero
                                historial_resultado = f"{pais_j1} pateó en secreto. ¡Le toca a {pais_j2} (J2) intentar atajar!"
                                rol_actual = "PATEAR_REGISTRADO"
                            
                            elif rol_actual == "PATEAR_REGISTRADO":
                                atajada_j2 = obj.numero
                                if tiro_guardado_j1 == atajada_j2:
                                    historial_resultado = f"¡El arquero de {pais_j2} tapó el disparo de {pais_j1} en el {atajada_j2}!"
                                    historial_j1[idx] = "❌"
                                    if muerte_subita: gol_j1_ms = "❌"
                                else:
                                    goles_j1 += 1
                                    historial_resultado = f"¡Gol de {pais_j1} al {tiro_guardado_j1}! El arquero de {pais_j2} voló al {atajada_j2}."
                                    historial_j1[idx] = "⚽"
                                    if muerte_subita: gol_j1_ms = "⚽"
                                
                                if not muerte_subita: tiros_restantes_j1 -= 1
                                verificar_tanda_fifa()
                                if estado_juego == "FIN": break
                                rol_actual = "ATAJAR"
                                historial_resultado += f" Ahora {pais_j2} patea en secreto..."

                            elif rol_actual == "ATAJAR":
                                tiro_guardado_j2 = obj.numero
                                historial_resultado = f"{pais_j2} pateó en secreto. ¡Le toca a {pais_j1} (J1) intentar atajar!"
                                rol_actual = "ATAJAR_REGISTRADO"
                            
                            elif rol_actual == "ATAJAR_REGISTRADO":
                                atajada_j1 = obj.numero
                                if tiro_guardado_j2 == atajada_j1:
                                    historial_resultado = f"¡El arquero de {pais_j1} tapó el disparo de {pais_j2} en el {atajada_j1}!"
                                    historial_j2[idx] = "❌"
                                    if muerte_subita: gol_j2_ms = "❌"
                                else:
                                    goles_j2 += 1
                                    historial_resultado = f"¡Gol de {pais_j2} al {tiro_guardado_j2}! El arquero de {pais_j1} fue al {atajada_j1}."
                                    historial_j2[idx] = "⚽"
                                    if muerte_subita: gol_j2_ms = "⚽"
                                
                                if not muerte_subita: tiros_restantes_j2 -= 1
                                verificar_tanda_fifa()
                                if estado_juego == "JUGANDO" and not muerte_subita:
                                    ronda_actual += 1
                                if estado_juego == "JUGANDO":
                                    rol_actual = "PATEAR"
                                    historial_resultado += f" {pais_j1} vuelve a patear..."
                            break

        pygame.display.flip()
        reloj.tick(60)