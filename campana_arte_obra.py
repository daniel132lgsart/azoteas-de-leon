"""
Arte del rediseño de 1-2: Los Andamios de la Obra
=================================================

Tema propio de obra: andamios, tablones, lonas, cajas de fusibles, drones,
compactadores, ductos de chispas, pasarela de inspección y descenso de toldos.

Todo el dibujo usa coordenadas del mundo menos (cam_x, cam_y). El HUD queda
fijo en pantalla. No cambia el arte del 1-1 ni de los demás niveles.
"""

import math
import random

import pygame

import arte
import campana

ANCHO = 960
ALTO = 540

PALETA = {
    "cielo_alto": (28, 26, 46),
    "cielo_medio": (78, 54, 70),
    "cielo_bajo": (202, 126, 78),
    "lejano": (48, 38, 46),
    "edificio": (74, 56, 54),
    "madera": (128, 86, 52),
    "madera_luz": (190, 138, 82),
    "acero": (92, 100, 106),
    "acero_luz": (150, 158, 160),
    "sombra": (34, 28, 30),
    "tela": (158, 62, 50),
    "tela_luz": (236, 184, 96),
    "luz": (255, 206, 118),
    "verde": (94, 194, 154),
    "rojo": (226, 82, 64),
    "azul": (86, 174, 212),
    "tinta": (22, 20, 24),
}

_FUENTES = {}


def _texto(pantalla, contenido, x, y, color, tam=13, negrita=False, anclaje="topleft"):
    clave = (tam, negrita)
    fuente = _FUENTES.get(clave)
    if fuente is None:
        fuente = pygame.font.SysFont("consolas", tam, bold=negrita)
        _FUENTES[clave] = fuente
    arte.texto(pantalla, fuente, contenido, x, y, color, anclaje)


def _panel(pantalla, rect, alpha=215, borde=None):
    arte.panel(pantalla, rect, (16, 14, 20, alpha), borde or PALETA["tela_luz"], 2)


def _visible(x, ancho, cx=0):
    # x ya viene en coordenadas de pantalla.
    return x + ancho > -80 and x < ANCHO + 80


# ---------------------------------------------------------------------------
# Fondo de obra
# ---------------------------------------------------------------------------

_CIUDAD = []
_azar = random.Random(122)
_x = -100
while _x < 2400:
    _w = _azar.randint(52, 120)
    _h = _azar.randint(50, 170)
    _ventanas = []
    for _vx in range(10, max(12, _w - 10), 16):
        for _vy in range(10, max(12, _h - 10), 18):
            if _azar.random() < 0.5:
                _ventanas.append((_vx, _vy, _azar.random()))
    _CIUDAD.append((_x, _w, _h, _ventanas))
    _x += _w + _azar.randint(4, 14)

_ESTRELLAS = [
    (72, 40), (188, 76), (310, 28), (446, 92), (585, 44), (720, 86),
    (862, 34), (930, 118), (132, 130), (260, 158), (410, 142), (600, 168),
    (790, 140), (890, 188), (48, 190),
]


def _fondo(pantalla, mundo):
    cx = round(mundo.cam_x)
    cy = round(mundo.cam_y)
    for i in range(90):
        t = i / 89
        if t < 0.55:
            color = arte.mezclar(PALETA["cielo_alto"], PALETA["cielo_medio"], t / 0.55)
        else:
            color = arte.mezclar(PALETA["cielo_medio"], PALETA["cielo_bajo"],
                                 (t - 0.55) / 0.45)
        pygame.draw.rect(pantalla, color, (0, i * 6, ANCHO, 7))

    for sx, sy in _ESTRELLAS:
        y = (sy - cy * 0.08) % 260
        if 0 <= y < 230:
            pygame.draw.rect(pantalla, (230, 218, 188), (sx, int(y), 2, 2))

    # Sol bajo y bruma de obra
    sol_y = 175 - cy * 0.04
    if -80 < sol_y < ALTO + 80:
        pygame.draw.circle(pantalla, (246, 162, 94), (148, round(sol_y)), 48)
        pygame.draw.circle(pantalla, (255, 206, 124), (148, round(sol_y)), 36)

    # Ciudad lejana con parallax vertical
    base = 500 - cy * 0.12
    for x, w, h, ventanas in _CIUDAD:
        sx = round(x - cx * 0.16)
        if sx + w < -20 or sx > ANCHO + 20:
            continue
        sy = base - h
        pygame.draw.rect(pantalla, PALETA["lejano"], (sx, sy, w, h))
        pygame.draw.rect(pantalla, PALETA["edificio"], (sx, sy, w, 5))
        for vx, vy, umbral in ventanas:
            color = (242, 190, 106) if 0.3 + 0.6 * mundo.progreso() > umbral else PALETA["edificio"]
            pygame.draw.rect(pantalla, color, (sx + vx, sy + vy, 3, 4))

    # Grúas y andamios del fondo
    for gx in (250, 1320, 2600, 3900, 5050):
        sx = round(gx - cx * 0.42)
        if sx < -200 or sx > ANCHO + 200:
            continue
        base_y = 510 - cy * 0.22
        mast_h = 230
        pygame.draw.rect(pantalla, (44, 34, 38), (sx, base_y - mast_h, 8, mast_h))
        pygame.draw.rect(pantalla, (72, 52, 48), (sx - 2, base_y - mast_h, 12, 5))
        for i in range(5):
            y = base_y - mast_h + 22 + i * 36
            pygame.draw.line(pantalla, (44, 34, 38), (sx, y), (sx + 8, y + 30), 2)
        brazo = 150
        pygame.draw.line(pantalla, (44, 34, 38), (sx, base_y - mast_h), (sx + brazo, base_y - mast_h - 10), 5)
        pygame.draw.line(pantalla, (44, 34, 38), (sx, base_y - mast_h), (sx - 40, base_y - mast_h - 26), 3)
        pygame.draw.line(pantalla, (44, 34, 38), (sx + brazo, base_y - mast_h - 10), (sx + brazo, base_y - mast_h + 35), 1)
        pygame.draw.rect(pantalla, (42, 32, 34), (sx + brazo - 4, base_y - mast_h + 32, 10, 8))
        pygame.draw.circle(pantalla, (226, 74, 58), (sx + 4, base_y - mast_h - 8), 3)

    # Polvo y luces de obra
    for i in range(14):
        px = (i * 149 + 40 - cx * 0.3) % (ANCHO + 80) - 40
        py = (i * 83 + 80 - cy * 0.16) % 320
        pygame.draw.rect(pantalla, (232, 188, 132), (int(px), int(py), 2, 2))
    pygame.draw.rect(pantalla, (30, 24, 28), (0, 510, ANCHO, 30))
    for i in range(0, ANCHO, 34):
        pygame.draw.line(pantalla, (72, 52, 44), (i, 510), (i + 16, 510), 2)


# ---------------------------------------------------------------------------
# Plataformas
# ---------------------------------------------------------------------------

def _andamio(pantalla, p, cx, cy, tema):
    x = p.rect.x - cx
    y = p.rect.y - cy
    w = p.rect.width
    h = p.rect.height
    if not _visible(x, w, cx):
        return
    # Sombra y plancha
    pygame.draw.rect(pantalla, PALETA["sombra"], (x, y + 9, w, 6))
    pygame.draw.rect(pantalla, PALETA["madera"], (x, y, w, 9))
    pygame.draw.rect(pantalla, PALETA["madera_luz"], (x, y, w, 3))
    for bx in range(x + 4, x + w, 28):
        pygame.draw.line(pantalla, (86, 58, 42), (bx, y), (bx, y + 9), 1)
    # Borde de peligro
    for bx in range(x, x + w, 22):
        pygame.draw.polygon(pantalla, PALETA["tela_luz"],
                            ((bx, y + 9), (bx + 11, y + 9), (bx + 8, y + 14), (bx, y + 14)))
        pygame.draw.polygon(pantalla, PALETA["tinta"],
                            ((bx + 11, y + 9), (bx + 20, y + 9), (bx + 12, y + 14), (bx + 8, y + 14)))
    # Soporte visible, sin cerrar todo el nivel
    alto_soporte = 26 if h <= 26 else 34
    for bx in (x + 5, x + w - 9):
        pygame.draw.rect(pantalla, PALETA["acero"], (bx, y + 14, 4, alto_soporte))
    if w > 80:
        pygame.draw.line(pantalla, PALETA["acero"], (x + 9, y + 20), (x + w - 11, y + 20 + alto_soporte // 2), 3)
        pygame.draw.line(pantalla, PALETA["acero_luz"], (x + w - 11, y + 20), (x + 9, y + 20 + alto_soporte // 2), 1)
    if h >= 60:
        pygame.draw.rect(pantalla, (48, 39, 36), (x, y + 14, w, min(24, h - 14)))
        for bx in range(x + 8, x + w, 34):
            pygame.draw.rect(pantalla, (78, 60, 44), (bx, y + 18, 3, 16))
    pygame.draw.rect(pantalla, (232, 184, 92), (x + w - 4, y, 4, 2))


def _pasarela(pantalla, p, cx, cy):
    x = p.rect.x - cx
    y = p.rect.y - cy
    w = p.rect.width
    if not _visible(x, w, cx):
        return
    pygame.draw.rect(pantalla, PALETA["sombra"], (x, y + 8, w, 5))
    pygame.draw.rect(pantalla, (34, 36, 38), (x, y, w, 8))
    pygame.draw.rect(pantalla, PALETA["acero_luz"], (x, y, w, 2))
    for bx in range(x + 3, x + w, 14):
        pygame.draw.line(pantalla, (72, 76, 78), (bx, y + 3), (bx + 4, y + 8), 1)
    for bx in (x + 10, x + w - 12):
        pygame.draw.rect(pantalla, PALETA["acero"], (bx, y - 24, 3, 24))
    pygame.draw.line(pantalla, PALETA["acero"], (x + 11, y - 24), (x + w - 11, y - 24), 2)
    for bx in range(x + 15, x + w - 15, 30):
        pygame.draw.line(pantalla, PALETA["acero"], (bx, y - 23), (bx, y), 1)
    _texto(pantalla, "INSPECCIÓN", x + w // 2, y - 37, PALETA["tela_luz"], 10, True, "centro_arriba")


def _toldo(pantalla, p, cx, cy):
    x = p.rect.x - cx
    y = p.rect.y - cy
    w = p.rect.width
    if not _visible(x, w, cx):
        return
    pygame.draw.line(pantalla, (58, 48, 42), (x + 10, y - 30), (x + 10, y), 2)
    pygame.draw.line(pantalla, (58, 48, 42), (x + w - 10, y - 30), (x + w - 10, y), 2)
    pygame.draw.rect(pantalla, PALETA["sombra"], (x, y + 5, w, 5))
    pygame.draw.polygon(pantalla, PALETA["tela"],
                        ((x, y), (x + w, y), (x + w - 8, y + 14), (x + 8, y + 14)))
    pygame.draw.polygon(pantalla, PALETA["tela_luz"],
                        ((x, y), (x + w, y), (x + w - 10, y + 4), (x + 10, y + 4)))
    for bx in range(x + 12, x + w - 12, 20):
        pygame.draw.line(pantalla, PALETA["tela_luz"], (bx, y + 8), (bx + 4, y + 13), 2)
    pygame.draw.rect(pantalla, PALETA["acero"], (x + 3, y + 14, 5, 5))


def _suelo(pantalla, p, cx, cy):
    x = p.rect.x - cx
    y = p.rect.y - cy
    w = p.rect.width
    h = p.rect.height
    if not _visible(x, w, cx):
        return
    pygame.draw.rect(pantalla, (58, 46, 42), (x, y, w, min(90, h)))
    pygame.draw.rect(pantalla, PALETA["madera_luz"], (x, y, w, 4))
    for bx in range(x, x + w, 56):
        pygame.draw.line(pantalla, (40, 32, 32), (bx, y), (bx, y + min(90, h)), 2)
    for bx in range(x + 20, x + w, 42):
        pygame.draw.rect(pantalla, (92, 70, 50), (bx, y + 8, 3, min(70, h - 8)))
    for bx in range(x, x + w, 26):
        pygame.draw.polygon(pantalla, PALETA["tela_luz"],
                            ((bx, y), (bx + 12, y), (bx + 8, y + 6), (bx, y + 6)))


def _elevador(pantalla, p, cx, cy, tiempo=0.0):
    x = p.rect.x - cx
    y = p.rect.y - cy
    w = p.rect.width
    if not _visible(x, w, cx):
        return
    # Cables y marco
    pygame.draw.line(pantalla, (62, 54, 48), (x + 14, y - 520), (x + 14, y), 2)
    pygame.draw.line(pantalla, (62, 54, 48), (x + w - 14, y - 520), (x + w - 14, y), 2)
    pygame.draw.rect(pantalla, PALETA["sombra"], (x, y + 8, w, 6))
    pygame.draw.rect(pantalla, PALETA["acero"], (x, y, w, 11))
    pygame.draw.rect(pantalla, PALETA["acero_luz"], (x, y, w, 3))
    for bx in range(x + 5, x + w, 20):
        pygame.draw.line(pantalla, (62, 68, 72), (bx, y + 4), (bx + 5, y + 11), 1)
    for lado in (x - 3, x + w - 1):
        pygame.draw.rect(pantalla, PALETA["acero"], (lado, y - 22, 4, 24))
    pygame.draw.line(pantalla, PALETA["acero"], (x - 1, y - 22), (x + w + 1, y - 22), 2)
    # Luz de ascensor
    color = PALETA["luz"] if int(tiempo * 3) % 2 == 0 else PALETA["tela_luz"]
    pygame.draw.rect(pantalla, color, (x + w // 2 - 4, y - 12, 8, 3))
    _texto(pantalla, "SUBE / BAJA", x + w // 2, y - 32, PALETA["tela_luz"], 9, True, "centro_arriba")


# ---------------------------------------------------------------------------
# Techos, cajas, batería, engranes, ductos y puerta
# ---------------------------------------------------------------------------

def _techo_obra(pantalla, techo, cx, cy):
    t = techo.rect
    x = t.x - cx
    y = t.y - cy
    w = t.width
    h = t.height
    if not _visible(x, w, cx):
        return
    if getattr(techo, "rompible", False):
        if getattr(techo, "roto", False):
            pygame.draw.rect(pantalla, (22, 20, 24), (x, y, w, h))
            pygame.draw.rect(pantalla, (58, 46, 42), (x, y, 10, h))
            pygame.draw.rect(pantalla, (58, 46, 42), (x + w - 10, y, 10, h))
            for i in range(4):
                pygame.draw.rect(pantalla, (120, 76, 58),
                                 (x + 14 + i * 24, y + h - 2 - (i % 2) * 3, 8, 3))
            _texto(pantalla, "HUECO", x + w // 2, y - 16, PALETA["tela_luz"], 9, True, "centro_arriba")
            return
        pygame.draw.rect(pantalla, (114, 72, 54), (x, y, w, h))
        for bx in range(x, x + w, 22):
            pygame.draw.rect(pantalla, (86, 54, 42), (bx, y, 2, h))
        pygame.draw.line(pantalla, (42, 30, 26), (x + w // 2 - 8, y + 3),
                         (x + w // 2 + 4, y + h - 4), 2)
        pygame.draw.line(pantalla, (42, 30, 26), (x + w // 2 + 4, y + 3),
                         (x + w // 2 - 4, y + h - 4), 1)
        _texto(pantalla, "TABIQUE", x + w // 2, y - 25, PALETA["tela_luz"], 9, True, "centro_arriba")
        pygame.draw.circle(pantalla, PALETA["luz"], (x + w - 12, y + h + 3), 3)
        return
    pygame.draw.rect(pantalla, (56, 50, 48), (x, y, w, h))
    pygame.draw.rect(pantalla, (98, 76, 52), (x, y, w, 4))
    for bx in range(x, x + w, 48):
        pygame.draw.line(pantalla, (34, 30, 30), (bx, y), (bx, y + h), 2)
    for bx in range(x + 18, x + w, 84):
        pygame.draw.rect(pantalla, (82, 58, 42), (bx, y + h - 6, 12, 6))
    if h < 50:
        _texto(pantalla, "TECHO BAJO", x + w // 2, y + h + 2, (214, 154, 96), 8, True, "centro_arriba")


def _caja(pantalla, caja, cx, cy):
    c = caja.rect
    x = c.x - cx
    y = c.y - cy
    if not _visible(x, c.width, cx):
        return
    pygame.draw.rect(pantalla, (38, 32, 30), (x - 3, y - 3, c.width + 6, c.height + 6))
    pygame.draw.rect(pantalla, (112, 104, 86), (x, y, c.width, c.height))
    pygame.draw.rect(pantalla, (58, 52, 44), (x + 4, y + 4, c.width - 8, c.height - 8))
    pygame.draw.rect(pantalla, (170, 140, 76), (x + 7, y + 7, 4, c.height - 14))
    pygame.draw.circle(pantalla, (46, 42, 38), (x + c.width - 10, y + 10), 3)
    if caja.abierta:
        pygame.draw.rect(pantalla, (20, 18, 20), (x + 10, y + 16, c.width - 20, 18))
        _texto(pantalla, "SIN", x + c.width // 2, y + 35, (134, 116, 96), 9, True, "centro_arriba")
        pygame.draw.circle(pantalla, (82, 70, 60), (x + c.width - 12, y + c.height - 12), 3)
    else:
        brillo = int(50 + caja.brillo * 90)
        pygame.draw.circle(pantalla, (min(255, brillo + 120), min(255, brillo + 80), 40),
                           (x + c.width // 2, y + 23), 13)
        _texto(pantalla, "?", x + c.width // 2, y + 12, (255, 232, 154), 23, True, "centro_arriba")
        pygame.draw.circle(pantalla, PALETA["luz"], (x + c.width - 12, y + c.height - 12), 3)
    pygame.draw.line(pantalla, (52, 44, 38), (x + 7, y + c.height + 3), (x + 7, y + c.height + 18), 2)


def _bateria(pantalla, bateria, cx, cy):
    if bateria.recogida:
        return
    b = bateria.rect
    x = b.x - cx
    y = b.y - cy
    if not _visible(x, b.width, cx):
        return
    pygame.draw.circle(pantalla, (86, 190, 212), (x + 10, y + 10), 18, 2)
    pygame.draw.rect(pantalla, PALETA["tinta"], (x + 1, y + 2, 18, 17))
    pygame.draw.rect(pantalla, PALETA["azul"], (x + 4, y + 4, 12, 13))
    pygame.draw.rect(pantalla, (208, 246, 255), (x + 5, y + 5, 3, 5))
    pygame.draw.rect(pantalla, PALETA["luz"], (x + 9, y + 12, 4, 3))
    pygame.draw.rect(pantalla, (196, 240, 246), (x + 7, y - 2, 6, 4))


def _engrane(pantalla, engrane, cx, cy):
    if engrane.recogido:
        return
    e = engrane.rect
    x = e.centerx - cx
    y = e.centery - cy
    if not _visible(x - 20, 40, cx):
        return
    pygame.draw.circle(pantalla, (255, 222, 140), (x, y), 15, 2)
    for i in range(8):
        a = math.radians(i * 45 + engrane.tiempo * 30)
        pygame.draw.rect(pantalla, PALETA["tela_luz"],
                         (x + math.cos(a) * 11 - 2, y + math.sin(a) * 11 - 2, 4, 4))
    pygame.draw.circle(pantalla, PALETA["tela_luz"], (x, y), 6)
    pygame.draw.circle(pantalla, (116, 76, 32), (x, y), 2)


def _ducto(pantalla, ducto, cx, cy):
    r = ducto.rect
    x = r.x - cx
    y = r.y - cy
    if not _visible(x, r.width, cx):
        return
    fase = ducto.fase()
    color = {"calma": (96, 156, 108), "aviso": PALETA["luz"], "chispa": PALETA["rojo"]}[fase]
    pygame.draw.rect(pantalla, (30, 28, 28), (x, y, r.width, r.height))
    pygame.draw.rect(pantalla, (100, 102, 96), (x + 2, y + 2, r.width - 4, 4))
    for bx in range(x + 4, x + r.width - 4, 6):
        pygame.draw.line(pantalla, (54, 52, 48), (bx, y + 2), (bx, y + 10), 1)
    pygame.draw.rect(pantalla, color, (x + 4, y - 5, r.width - 8, 3))
    _texto(pantalla, "DUCTO", x + r.width // 2, y - 18, color, 8, True, "centro_arriba")
    if fase == "aviso":
        pygame.draw.circle(pantalla, (255, 218, 126), (x + r.width // 2, y - 10), 5, 1)
    if fase == "chispa":
        z = ducto.zona
        sx = z.x - cx
        sy = z.y - cy
        for i in range(9):
            px = sx + 5 + (i * 7) % (z.width - 10)
            py = sy + 15 + (i * 29) % (z.height - 20)
            pygame.draw.line(pantalla, (255, 190, 86), (px, py + 8), (px + 2, py), 2)
        pygame.draw.rect(pantalla, (255, 174, 72, 70), (sx, sy, z.width, z.height), 1)
        for chispa in ducto.chispas[:12]:
            pygame.draw.rect(pantalla, (255, 226, 150),
                             (chispa[0] - cx, chispa[1] - cy, 2, 3))


def _puerta(pantalla, meta, cx, cy):
    r = meta.rect
    x = r.x - cx
    y = r.y - cy
    if not _visible(x, r.width, cx):
        return
    pygame.draw.polygon(pantalla, (250, 186, 92),
                        ((x - 30, y + r.height), (x + r.width // 2, y - 14),
                         (x + r.width + 30, y + r.height)))
    pygame.draw.rect(pantalla, (38, 30, 30), (x - 9, y - 8, r.width + 18, r.height + 8))
    pygame.draw.rect(pantalla, (98, 66, 48), (x, y + 8, r.width, r.height - 8))
    pygame.draw.rect(pantalla, PALETA["luz"], (x + 5, y + 13, r.width - 10, r.height - 13), 2)
    pygame.draw.rect(pantalla, (238, 168, 76), (x + 12, y + 20, r.width - 24, r.height - 26))
    _texto(pantalla, "SALIDA", x + r.width // 2, y - 26, PALETA["luz"], 9, True, "centro_arriba")
    pygame.draw.rect(pantalla, (22, 20, 22), (x + r.width - 12, y + 8, 10, 25))


def _banderin(pantalla, b, cx, cy):
    x = b.x - cx
    y = b.pie_y - cy
    if not _visible(x - 30, 60, cx):
        return
    pygame.draw.rect(pantalla, (48, 40, 34), (x - 3, y - 88, 5, 88))
    pygame.draw.rect(pantalla, PALETA["luz"] if b.activo else (132, 108, 84),
                     (x - 7, y - 92, 13, 6))
    onda = math.sin(b.tiempo * 5) * 4
    if b.activo:
        pygame.draw.polygon(pantalla, PALETA["tela_luz"],
                            ((x + 2, y - 84), (x + 48, y - 76 + onda), (x + 2, y - 54)))
        pygame.draw.polygon(pantalla, (220, 154, 62),
                            ((x + 2, y - 72), (x + 34, y - 68 + onda), (x + 2, y - 58)))
    else:
        pygame.draw.polygon(pantalla, (90, 78, 66),
                            ((x + 2, y - 84), (x + 34, y - 77 + onda), (x + 2, y - 58)))


# ---------------------------------------------------------------------------
# Enemigos y decoraciones
# ---------------------------------------------------------------------------

def _dron_limpieza(pantalla, dron, cx, cy):
    if not dron.vivo and dron.aplastado <= 0:
        return
    x = dron.rect.x - cx
    y = dron.rect.y - cy
    if not _visible(x, dron.rect.width, cx):
        return
    if not dron.vivo:
        pygame.draw.rect(pantalla, (58, 54, 50), (x, y + 18, 36, 8))
        pygame.draw.rect(pantalla, (150, 112, 70), (x + 8, y + 20, 4, 3))
        return
    pygame.draw.line(pantalla, (60, 52, 46), (x + 7, y + 2), (x + 29, y + 2), 2)
    pygame.draw.rect(pantalla, (36, 32, 32), (x + 4, y + 3, 28, 18))
    pygame.draw.rect(pantalla, PALETA["acero"], (x + 7, y + 5, 22, 13))
    pygame.draw.rect(pantalla, PALETA["azul"], (x + 10, y + 8, 6, 4))
    pygame.draw.circle(pantalla, PALETA["rojo"], (x + 26, y + 11), 3)
    pygame.draw.line(pantalla, PALETA["acero_luz"], (x + 6, y + 21), (x + 6, y + 27), 2)
    pygame.draw.line(pantalla, PALETA["acero_luz"], (x + 30, y + 21), (x + 30, y + 27), 2)
    pygame.draw.circle(pantalla, (86, 154, 156), (x + 12, y + 27), 6)
    pygame.draw.line(pantalla, (202, 238, 230), (x + 7, y + 30), (x + 17, y + 30), 2)


def _dron_inspeccion(pantalla, dron, cx, cy):
    if not dron.vivo and dron.aplastado <= 0:
        return
    x = dron.rect.x - cx
    y = dron.rect.y - cy
    if not _visible(x, dron.rect.width, cx):
        return
    for ox, oy, vida in dron.onda:
        sx = ox - cx
        sy = oy - cy
        pygame.draw.rect(pantalla, (232, 174, 92),
                         (sx, sy, max(1, int(3 * vida / 0.45)), 2))
    if not dron.vivo:
        pygame.draw.line(pantalla, (156, 126, 80), (x, y + 18), (x + 16, y + 24), 2)
        pygame.draw.line(pantalla, (156, 126, 80), (x + 18, y + 16), (x + 30, y + 25), 2)
        return
    pygame.draw.rect(pantalla, (36, 32, 30), (x + 4, y + 3, 26, 16))
    pygame.draw.rect(pantalla, PALETA["acero_luz"], (x + 7, y + 5, 20, 11))
    pygame.draw.circle(pantalla, PALETA["luz"], (x + 17, y + 10), 4)
    pygame.draw.line(pantalla, PALETA["acero"], (x + 2, y + 8), (x + 7, y + 8), 2)
    pygame.draw.line(pantalla, PALETA["acero"], (x + 27, y + 8), (x + 32, y + 8), 2)
    pygame.draw.rect(pantalla, PALETA["tela"], (x + 8, y + 19, 18, 5))
    pygame.draw.line(pantalla, (214, 184, 120), (x + 17, y + 24), (x + 17, y + 29), 1)


def _robot(pantalla, robot, cx, cy):
    x = robot.rect.x - cx
    y = robot.rect.y - cy
    if not _visible(x, robot.rect.width, cx):
        return
    if robot.estado == "lanzado":
        pygame.draw.line(pantalla, (234, 156, 86), (x - 18, y + 8), (x - 5, y + 8), 3)
        pygame.draw.line(pantalla, (234, 156, 86), (x - 18, y + 18), (x - 5, y + 18), 2)
        pygame.draw.rect(pantalla, (52, 46, 42), (x + 4, y + 3, 34, 24))
        pygame.draw.rect(pantalla, PALETA["acero_luz"], (x + 8, y + 6, 26, 14))
        pygame.draw.rect(pantalla, PALETA["rojo"], (x + 12, y + 10, 6, 4))
        pygame.draw.circle(pantalla, PALETA["acero"], (x + 10, y + 24), 4)
        pygame.draw.circle(pantalla, PALETA["acero"], (x + 32, y + 24), 4)
        return
    alto = 18 if robot.estado == "retraido" else 38
    pygame.draw.rect(pantalla, (28, 24, 24), (x, y, 42, alto))
    pygame.draw.rect(pantalla, (80, 70, 64), (x + 4, y + 4, 34, alto - 8))
    pygame.draw.rect(pantalla, PALETA["acero"], (x + 8, y + 7, 26, max(5, alto - 18)))
    pygame.draw.rect(pantalla, (46, 40, 38), (x + 2, y + alto - 7, 38, 7))
    for bx in range(x + 4, x + 40, 9):
        pygame.draw.rect(pantalla, (112, 82, 50), (bx, y + alto - 5, 5, 3))
    pygame.draw.rect(pantalla, PALETA["rojo"] if robot.estado == "activo" else (140, 92, 58),
                     (x + 26, y + 6, 6, 4))
    pygame.draw.rect(pantalla, (202, 156, 82), (x + 8, y + 6, 4, 4))
    if robot.estado == "retraido":
        pygame.draw.rect(pantalla, (220, 166, 82), (x + 11, y + 2, 20, 3))
        _texto(pantalla, "CONTACTO", x + 21, y - 18, PALETA["tela_luz"], 8, True, "centro_arriba")
    else:
        pygame.draw.line(pantalla, (46, 40, 36), (x + 4, y + 12), (x + 2, y + 24), 2)
        pygame.draw.line(pantalla, (46, 40, 36), (x + 38, y + 12), (x + 40, y + 24), 2)


def _decoraciones(pantalla, mundo, cx, cy):
    for signo in mundo.definicion.decoracion:
        x = signo["x"] - cx
        y = signo.get("y", 0) - cy
        if x < -220 or x > ANCHO + 220:
            continue
        texto = signo.get("texto", "")
        if signo.get("tipo") == "sign":
            ancho = max(96, arte.fuente("chica").size(texto)[0] + 24)
            pygame.draw.rect(pantalla, (24, 20, 20), (x - ancho // 2, y, ancho, 28))
            pygame.draw.rect(pantalla, (98, 70, 46), (x - ancho // 2 + 3, y + 3, ancho - 6, 22))
            pygame.draw.rect(pantalla, PALETA["tela_luz"], (x - ancho // 2 + 3, y + 3, 4, 22))
            _texto(pantalla, texto, x, y + 7, (240, 220, 178), 11, True, "centro_arriba")
        else:
            _texto(pantalla, texto, x, y, PALETA["tela_luz"], 17, True, "centro_arriba")


def _particulas(pantalla, mundo, cx, cy):
    for p in mundo.particulas:
        if not _visible(round(p.x - cx), 4):
            continue
        tam = max(1, round(p.tamano * (p.vida / max(0.01, p.vida_inicial))))
        pygame.draw.rect(pantalla, p.color, (round(p.x - cx), round(p.y - cy), tam, tam))
    for pulso in mundo.pulsos:
        radio = round(18 + pulso["tiempo"] * 220)
        pygame.draw.circle(pantalla, (140, 224, 230),
                           (round(pulso["x"] - cx), round(pulso["y"] - cy)), radio, 2)


def _jugador(pantalla, mundo, cx, cy):
    if mundo.invulnerable > 0 and int(mundo.tiempo * 20) % 2 == 0:
        return
    if mundo.tiene_bateria:
        px = mundo.jugador.rect.x - cx + 4
        py = mundo.jugador.rect.y - cy + 24
        brillo = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.circle(brillo, (80, 190, 220, 55), (20, 20), 16)
        pygame.draw.circle(brillo, (224, 250, 255, 80), (20, 20), 8)
        pantalla.blit(brillo, (px - 16, py - 16))
    arte.dibujar_jugador(pantalla, mundo, cx, cy)


# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------

def _icono_bateria(pantalla, x, y, cargada):
    pygame.draw.rect(pantalla, PALETA["tinta"], (x, y, 13, 20))
    pygame.draw.rect(pantalla, PALETA["acero_luz"] if cargada else (86, 80, 72),
                     (x + 1, y + 1, 11, 17), 1)
    pygame.draw.rect(pantalla, PALETA["azul"] if cargada else (64, 56, 52),
                     (x + 4, y + 4, 5, 11))
    pygame.draw.rect(pantalla, (220, 248, 255) if cargada else (84, 76, 68),
                     (x + 5, y + 5, 2, 5))
    pygame.draw.rect(pantalla, PALETA["acero"], (x + 5, y - 2, 3, 3))


def _hud(pantalla, mundo):
    _panel(pantalla, (16, 14, 390, 62), 220)
    _texto(pantalla, "1-2 · LOS ANDAMIOS DE LA OBRA", 28, 21, PALETA["tela_luz"], 13, True)
    _texto(pantalla, "OBJETIVO 40 s", 28, 42, (242, 226, 193), 12)
    _icono_bateria(pantalla, 205, 41, mundo.tiene_bateria)
    estado = "EN MOCHILA" if mundo.tiene_bateria else "SIN CARGA"
    _texto(pantalla, estado, 225, 40, PALETA["luz"] if mundo.tiene_bateria else (218, 202, 178), 11, True)
    pygame.draw.circle(pantalla, PALETA["tela_luz"], (330, 48), 7)
    pygame.draw.circle(pantalla, PALETA["tinta"], (330, 48), 3)
    _texto(pantalla, f"{mundo.engranes_recogidos}/{mundo.engranes_total}", 344, 40,
           (242, 226, 193), 12, True)
    _texto(pantalla, "ENGRANES", 344, 55, (204, 190, 166), 9)

    _panel(pantalla, (760, 14, 184, 62), 220)
    _texto(pantalla, "TIEMPO", 852, 21, (242, 226, 193), 12, False, "centro_arriba")
    color = PALETA["tela_luz"] if mundo.tiempo <= 40 else (244, 132, 92)
    _texto(pantalla, f"{mundo.tiempo:05.1f}", 852, 35, color, 20, True, "centro_arriba")
    _texto(pantalla, "/ 40 s", 852, 56, (210, 200, 184), 11, False, "centro_arriba")

    if mundo.mensajes:
        mensaje = mundo.mensajes[-1]["texto"]
        ancho = max(180, arte.fuente("chica").size(mensaje)[0] + 36)
        _panel(pantalla, (ANCHO // 2 - ancho // 2, 86, ancho, 24), 215, PALETA["tela_luz"])
        _texto(pantalla, mensaje, ANCHO // 2, 89, (242, 226, 193), 11, False, "centro_arriba")


# ---------------------------------------------------------------------------
# Nivel completo
# ---------------------------------------------------------------------------

def _dibujar_nivel_andamios(pantalla, mundo):
    cx = round(mundo.cam_x)
    cy = round(mundo.cam_y)
    _fondo(pantalla, mundo)
    for plataforma in mundo.suelos:
        tipo = plataforma.tipo
        if tipo == "elevador":
            _elevador(pantalla, plataforma, cx, cy, mundo.tiempo)
        elif tipo == "pasarela":
            _pasarela(pantalla, plataforma, cx, cy)
        elif tipo == "toldo":
            _toldo(pantalla, plataforma, cx, cy)
        elif tipo == "suelo":
            _suelo(pantalla, plataforma, cx, cy)
        else:
            _andamio(pantalla, plataforma, cx, cy, PALETA)

    for techo in mundo.techos:
        _techo_obra(pantalla, techo, cx, cy)

    for ducto in mundo.ductos:
        _ducto(pantalla, ducto, cx, cy)
    for caja in mundo.cajas:
        _caja(pantalla, caja, cx, cy)
    for bateria in mundo.baterias:
        _bateria(pantalla, bateria, cx, cy)
    for engrane in mundo.engranes_sueltos:
        _engrane(pantalla, engrane, cx, cy)

    for banderin in mundo.banderines:
        _banderin(pantalla, banderin, cx, cy)
    if mundo.meta is not None:
        _puerta(pantalla, mundo.meta, cx, cy)

    for enemigo in mundo.enemigos:
        if enemigo.tipo == "limpieza":
            _dron_limpieza(pantalla, enemigo, cx, cy)
        elif enemigo.tipo == "inspeccion":
            _dron_inspeccion(pantalla, enemigo, cx, cy)
        elif enemigo.tipo == "robot":
            _robot(pantalla, enemigo, cx, cy)

    _decoraciones(pantalla, mundo, cx, cy)
    _jugador(pantalla, mundo, cx, cy)
    _particulas(pantalla, mundo, cx, cy)
    _hud(pantalla, mundo)


def dibujar_nivel_andamios(pantalla, mundo):
    _dibujar_nivel_andamios(pantalla, mundo)
