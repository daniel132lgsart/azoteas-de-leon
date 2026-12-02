"""Arte del Centinela Chatarra y su arena de pasarela."""

import math

import pygame

import arte
import campana_arte as base

ANCHO = base.ANCHO
ALTO = base.ALTO
NOCHE = (18, 16, 30)
NOCHE2 = (64, 36, 52)
NEON = (255, 196, 86)
ROJO = (228, 74, 68)
CIAN = (90, 222, 228)
VERDE = (98, 220, 150)
GRIS = (92, 96, 108)
GRIS2 = (148, 154, 166)
CREMA = (246, 226, 190)
TINTA = (14, 12, 18)


def _txt(p, t, x, y, c, tam=12, negrita=False, anclaje="topleft"):
    base._texto(p, t, x, y, c, tam, negrita, anclaje)


def _panel(p, r, alpha=225, borde=None):
    base._panel(p, r, alpha, borde or NEON)


def _fondo(p, combate):
    for i in range(90):
        t = i / 89
        color = arte.mezclar(NOCHE, NOCHE2, t)
        pygame.draw.rect(p, color, (0, i * 6, ANCHO, 7))
    for i in range(22):
        x = (i * 73 + 20) % ANCHO
        y = (i * 47) % 250
        pygame.draw.rect(p, (146, 138, 162) if i % 3 else NEON, (x, y, 2, 2))
    # Edificios del cine y público.
    for i in range(12):
        x = -40 + i * 88
        h = 120 + (i * 53) % 150
        pygame.draw.rect(p, (34, 26, 42), (x, 440 - h, 82, h + 100))
        for j in range(4):
            if (i + j) % 2:
                pygame.draw.rect(p, (100, 74, 74), (x + 12 + j * 16, 440 - h + 16, 5, 8))
    # Cadenas y cables del techo.
    for i in range(5):
        x = 60 + i * 210
        pygame.draw.line(p, (46, 38, 50), (x, 0), (x - 50, 200), 2)
        pygame.draw.circle(p, (86, 74, 82), (x - 50, 200), 3)
    _txt(p, "LA ÚLTIMA FUNCIÓN", ANCHO // 2, 22, NEON, 22, True, "centro_arriba")


def _pasarela(p, combate):
    pygame.draw.rect(p, (24, 22, 30), (0, 452, ANCHO, 88))
    pygame.draw.rect(p, (92, 82, 80), (0, 460, ANCHO, 10))
    for x in range(0, ANCHO, 32):
        pygame.draw.rect(p, (52, 46, 52), (x, 470, 3, 70))
        pygame.draw.rect(p, (132, 112, 96), (x, 466, 26, 2))
    # Plataforma alta para esquivar el plasma medio.
    r = combate.suelos[1].rect
    pygame.draw.rect(p, (64, 56, 60), r)
    pygame.draw.rect(p, (176, 146, 110), (r.x, r.y, r.w, 4))
    for x in range(r.x + 6, r.right, 20):
        pygame.draw.circle(p, NEON, (x, r.y + 10), 2)
    # Abismo
    for i in range(8):
        pygame.draw.line(p, (42, 26, 40), (i * 140, 540), (i * 90 + 40, 440), 2)


def _palanca(p, combate):
    r = combate.palanca
    pygame.draw.rect(p, (34, 26, 30), (r.x - 10, r.y - 8, r.w + 20, r.h + 12))
    pygame.draw.rect(p, (122, 72, 52), (r.x, r.y, r.w, r.h))
    pygame.draw.rect(p, ROJO, (r.x + 6, r.y + 8, r.w - 12, 14))
    pygame.draw.rect(p, (70, 46, 36), (r.x + r.w // 2 - 3, r.y + 22, 6, 48))
    pygame.draw.circle(p, ROJO, (r.x + r.w // 2, r.y + 18), 6)
    pygame.draw.polygon(p, ROJO, ((r.x + r.w // 2 - 16, r.y + 6),
                                  (r.x + r.w // 2 + 16, r.y + 6),
                                  (r.x + r.w // 2, r.y - 16)))
    _txt(p, "CORTE", r.centerx, r.y - 36, ROJO, 10, True, "centro_arriba")


def _jefe(p, combate):
    j = combate.jefe_rect
    fase2 = combate.fase2
    cuerpo = (86, 62, 62) if not fase2 else (120, 54, 52)
    pygame.draw.rect(p, (22, 18, 22), (j.x - 8, j.y + 8, j.w + 16, j.h + 10))
    pygame.draw.rect(p, cuerpo, j)
    pygame.draw.rect(p, (168, 130, 96), (j.x + 6, j.y + 6, j.w - 12, 12))
    pygame.draw.rect(p, (48, 38, 42), (j.x + 12, j.y + 26, j.w - 24, 42))
    # Ojos.
    ojo = ROJO if fase2 else CIAN
    pygame.draw.circle(p, ojo, (j.centerx - 18, j.y + 40), 6)
    pygame.draw.circle(p, ojo, (j.centerx + 18, j.y + 40), 6)
    pygame.draw.circle(p, (255, 250, 220), (j.centerx - 18, j.y + 40), 2)
    pygame.draw.circle(p, (255, 250, 220), (j.centerx + 18, j.y + 40), 2)
    # Boca y brazos.
    pygame.draw.rect(p, (28, 22, 26), (j.centerx - 30, j.y + 62, 60, 12))
    for i in range(5):
        pygame.draw.rect(p, (180, 150, 110), (j.centerx - 26 + i * 13, j.y + 64, 7, 7))
    pygame.draw.rect(p, (70, 56, 58), (j.x - 16, j.y + 64, 16, 62))
    pygame.draw.rect(p, (70, 56, 58), (j.right, j.y + 64, 16, 62))
    pygame.draw.rect(p, (44, 36, 40), (j.centerx - 36, j.bottom - 36, 26, 30))
    pygame.draw.rect(p, (44, 36, 40), (j.centerx + 10, j.bottom - 36, 26, 30))
    # Turbina de fase 2.
    if fase2:
        pygame.draw.circle(p, (30, 26, 30), (j.centerx, j.y + 90), 22)
        for i in range(6):
            a = math.radians(i * 60 + combate.tiempo * 180)
            pygame.draw.line(p, (220, 120, 70), (j.centerx, j.y + 90),
                             (j.centerx + math.cos(a) * 20, j.y + 90 + math.sin(a) * 20), 4)
        _txt(p, "TURBINA", j.centerx, j.y + 112, ROJO, 8, True, "centro_arriba")
    # Antena expuesta.
    if combate.enfriando > 0:
        a = combate.antena
        pygame.draw.rect(p, (44, 34, 36), a)
        pygame.draw.circle(p, NEON, (a.centerx, a.y), 7)
        pygame.draw.line(p, NEON, (a.centerx, a.y), (a.centerx, a.y - 18), 3)
        pygame.draw.circle(p, (255, 250, 200), (a.centerx, a.y - 18), 3)
        _txt(p, "ANTENA · PISA", a.centerx, a.y - 42, NEON, 9, True, "centro_arriba")
    if combate.estado_ataque == "salto":
        _txt(p, "SALTO PESADO", j.centerx, j.y - 20, ROJO, 11, True, "centro_arriba")


def _proyectiles(p, combate):
    for proj in combate.proyectiles:
        r = proj["rect"]
        color = CIAN if r.y > 420 else NEON
        pygame.draw.rect(p, (30, 26, 34), (r.x - 3, r.y - 3, r.w + 6, r.h + 6))
        pygame.draw.rect(p, color, r)
        pygame.draw.rect(p, (255, 255, 235), (r.x + 3, r.y + 2, r.w - 6, 2))
    for pieza in combate.piezas:
        r = pieza["rect"]
        pygame.draw.rect(p, (70, 54, 50), (r.x - 2, r.y - 2, r.w + 4, r.h + 4))
        pygame.draw.rect(p, (170, 124, 82), r)
    for chispa in combate.chispas:
        if not chispa["activa"]:
            continue
        r = chispa["rect"]
        pygame.draw.circle(p, CIAN, (r.centerx, r.centery), 7)
        pygame.draw.circle(p, (240, 255, 240), (r.centerx, r.centery), 3)


def _hud(p, combate):
    _panel(p, (14, 12, 360, 78), 228)
    _txt(p, "CENTINELA CHATARRA", 26, 18, NEON, 13, True)
    _txt(p, f"VIDA {combate.vida}/{combate.vida_max}", 26, 38, CREMA, 11, True)
    for i in range(combate.vida_max):
        color = ROJO if i < combate.vida else (70, 54, 58)
        pygame.draw.rect(p, color, (26 + i * 26, 56, 20, 9))
    _txt(p, f"NELLI {combate.salud_jugador}/3", 220, 38, CREMA, 11, True)
    pygame.draw.rect(p, (32, 26, 30), (26, 72, 300, 5))
    pygame.draw.rect(p, (168, 104, 70) if combate.fase2 else (70, 126, 146),
                     (26, 72, int(300 * min(1.0, combate.vida / combate.vida_max)), 5))
    _panel(p, (14, 98, 360, 24), 220, ROJO if combate.fase2 else NEON)
    estado = "FASE 2 · TURBINA" if combate.fase2 else ("MOTORES EN FRÍO" if combate.enfriando > 0 else "PATRULLA")
    _txt(p, estado, 26, 103, ROJO if combate.fase2 else NEON, 10, True)
    _txt(p, "E · CHISPA   ESPACIO · SALTO", ANCHO - 28, 24, CREMA, 11, True, "topright")
    _txt(p, "PALANCA: pasa por debajo durante el salto", ANCHO - 28, 42, ROJO, 9, True, "topright")
    if combate.aviso:
        ancho = 300
        _panel(p, (ANCHO // 2 - ancho // 2, 130, ancho, 28), 230, ROJO)
        _txt(p, combate.aviso, ANCHO // 2, 136, CREMA, 12, True, "centro_arriba")


def dibujar_centinela(pantalla, combate, derrota=False, seleccion=0):
    _fondo(pantalla, combate)
    _pasarela(pantalla, combate)
    _palanca(pantalla, combate)
    _jefe(pantalla, combate)
    _proyectiles(pantalla, combate)
    arte.dibujar_jugador(pantalla, combate, 0)
    _hud(pantalla, combate)
    if derrota:
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((8, 6, 10, 170))
        pantalla.blit(velo, (0, 0))
        _panel(pantalla, (260, 160, 440, 210), 238, ROJO)
        _txt(pantalla, "EL CENTINELA RESISTIÓ", ANCHO // 2, 186, ROJO, 20, True, "centro_arriba")
        _txt(pantalla, "Puedes reintentar en la arena con el guante.", ANCHO // 2,
             218, CREMA, 11, False, "centro_arriba")
        for i, etiqueta in enumerate(("REINTENTAR", "MENÚ")):
            y = 272 + i * 38
            color = NEON if i == seleccion else CREMA
            if i == seleccion:
                pygame.draw.polygon(pantalla, NEON,
                                    ((ANCHO // 2 - 120, y + 8),
                                     (ANCHO // 2 - 104, y - 2),
                                     (ANCHO // 2 - 104, y + 18)))
            _txt(pantalla, etiqueta, ANCHO // 2, y, color, 14, True, "centro_arriba")
