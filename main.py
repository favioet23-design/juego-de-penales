import pygame
import sys
import os
from juegos import juego_bot, juego_multijugador, records

pygame.init()

ANCHO = 800
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Menú - Duelo de Penales FIFA")

# Colores del menú
FONDO = (15, 32, 67)
BLANCO = (255, 255, 255)
CELESTE_BRILLO = (135, 206, 235)
BOTON_NORMAL = (40, 80, 150)
BOTON_HOVER = (60, 120, 220)
TEXTO_SECUNDARIO = (170, 190, 220)
VERDE_ACCENTO = (46, 204, 113)

fuente_titulo = pygame.font.Font(None, 65)
fuente_boton = pygame.font.Font(None, 35)
fuente_sub = pygame.font.Font(None, 30)

def dibujar_boton(texto, x, y, ancho, alto, mouse_pos):
    rect = pygame.Rect(x, y, ancho, alto)
    col = BOTON_HOVER if rect.collidepoint(mouse_pos) else BOTON_NORMAL
    pygame.draw.rect(pantalla, col, rect, 0, 10)
    pygame.draw.rect(pantalla, BLANCO, rect, 2, 10)
    
    txt = fuente_boton.render(texto, True, BLANCO)
    txt_rect = txt.get_rect(center=(x + ancho//2, y + alto//2))
    pantalla.blit(txt, txt_rect)
    return rect

reloj = pygame.time.Clock()
ejecutando = True

while ejecutando:
    pantalla.fill(FONDO)
    mouse_pos = pygame.mouse.get_pos()
    
    # --- TÍTULO ---
    titulo = fuente_titulo.render("DUELO DE PENALES", True, BLANCO)
    pantalla.blit(titulo, (titulo.get_rect(center=(ANCHO//2, 80))))
    
    sub_titulo = fuente_sub.render("Reglas Oficiales de la FIFA", True, CELESTE_BRILLO)
    pantalla.blit(sub_titulo, (sub_titulo.get_rect(center=(ANCHO//2, 130))))

    # --- BOTONES DE MODOS DE JUEGO ---
    btn_ia = dibujar_boton("1 Jugador (vs IA)", 150, 180, 500, 60, mouse_pos)
    btn_2p = dibujar_boton("2 Jugadores (Local)", 150, 260, 500, 60, mouse_pos)
    btn_salir = dibujar_boton("Salir del Juego", 150, 340, 500, 60, mouse_pos)

    # --- PANEL DE RÉCORDS ---
    pygame.draw.rect(pantalla, (10, 20, 45), (100, 430, 600, 130), 0, 12)
    pygame.draw.rect(pantalla, VERDE_ACCENTO, (100, 430, 600, 130), 2, 12)
    
    txt_rec_tit = fuente_sub.render("🏆 HISTORIAL DE RÉCORDS", True, VERDE_ACCENTO)
    pantalla.blit(txt_rec_tit, (txt_rec_tit.get_rect(center=(ANCHO//2, 455))))

    # Cargar récords dinámicamente
    datos = records.obtener_records()
    rec_ia_str = f"vs IA -> Tú: {datos['vs_ia']['jugador']} | IA: {datos['vs_ia']['ia']}"
    rec_2p_str = f"vs 2p -> J1: {datos['vs_2p']['jugador_1']} | J2: {datos['vs_2p']['jugador_2']}"

    txt_rec_ia = fuente_sub.render(rec_ia_str, True, BLANCO)
    txt_rec_2p = fuente_sub.render(rec_2p_str, True, TEXTO_SECUNDARIO)

    pantalla.blit(txt_rec_ia, (txt_rec_ia.get_rect(center=(ANCHO//2, 495))))
    pantalla.blit(txt_rec_2p, (txt_rec_2p.get_rect(center=(ANCHO//2, 530))))

    # --- EVENTOS ---
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
            
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if btn_ia.collidepoint(mouse_pos):
                juego_bot.iniciar_juego(pantalla)
            elif btn_2p.collidepoint(mouse_pos):
                juego_multijugador.iniciar_juego(pantalla)
            elif btn_salir.collidepoint(mouse_pos):
                ejecutando = False

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()
sys.exit()