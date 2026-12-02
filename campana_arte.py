"""
Arte de la campaña de Azoteas de León
=====================================

Temas de los niveles 1-2 a 1-5, HUD de campaña, menús, resultados,
jefe y pantalla de cierre. Todo se dibuja con rectángulos y texto sin
suavizado; no hay imágenes externas.

El nivel 1-1 conserva su arte propio en arte.py.
"""

import math
import random

import pygame

import arte
import campana

ANCHO = 960
ALTO = 540

_FUENTES_TEXTO = {}

TEMAS = {
    "tendedero": {
        "cielo_alto": (32, 38, 74), "cielo_medio": (58, 86, 128),
        "cielo_bajo": (110, 150, 176), "lejano": (48, 62, 88),
        "edificio": (64, 78, 100), "techo": (112, 84, 62),
        "techo_luz": (168, 126, 86), "tela": (58, 150, 142),
        "tela_clara": (192, 226, 214), "luz": (238, 200, 126),
    },
    "rafagas": {
        "cielo_alto": (72, 42, 70), "cielo_medio": (156, 88, 82),
        "cielo_bajo": (234, 164, 94), "lejano": (92, 58, 64),
        "edificio": (122, 78, 66), "techo": (148, 82, 56),
        "techo_luz": (208, 132, 82), "tela": (196, 84, 72),
        "tela_clara": (244, 200, 118), "luz": (250, 214, 138),
    },
    "marquesina": {
        "cielo_alto": (28, 22, 54), "cielo_medio": (76, 44, 92),
        "cielo_bajo": (150, 86, 104), "lejano": (48, 34, 62),
        "edificio": (74, 52, 78), "techo": (94, 62, 58),
        "techo_luz": (178, 110, 78), "tela": (112, 72, 148),
        "tela_clara": (232, 178, 104), "luz": (255, 214, 126),
    },
    "funcion": {
        "cielo_alto": (20, 16, 34), "cielo_medio": (54, 28, 52),
        "cielo_bajo": (110, 52, 58), "lejano": (36, 24, 38),
        "edificio": (66, 38, 44), "techo": (84, 48, 44),
        "techo_luz": (160, 88, 58), "tela": (146, 52, 48),
        "tela_clara": (232, 174, 86), "luz": (255, 218, 130),
    },
    "andamios": {
        "cielo_alto": (30, 28, 48), "cielo_medio": (82, 58, 76),
        "cielo_bajo": (206, 130, 80), "lejano": (52, 42, 48),
        "edificio": (78, 60, 58), "techo": (104, 74, 52),
        "techo_luz": (182, 134, 80), "tela": (166, 70, 54),
        "tela_clara": (240, 190, 106), "luz": (255, 206, 116),
    },
    "arena": {
        "cielo_alto": (16, 12, 24), "cielo_medio": (48, 24, 36),
        "cielo_bajo": (96, 44, 46), "lejano": (30, 20, 28),
        "edificio": (58, 34, 40), "techo": (78, 46, 44),
        "techo_luz": (150, 88, 58), "tela": (156, 58, 50),
        "tela_clara": (242, 188, 104), "luz": (255, 218, 130),
    },
}


def _tema(mundo):
    return TEMAS.get(mundo.definicion.tema, TEMAS["tendedero"])


def _texto(pantalla, contenido, x, y, color, tam=14, negrita=False, anclaje="topleft"):
    clave = (tam, negrita)
    fuente = _FUENTES_TEXTO.get(clave)
    if fuente is None:
        fuente = pygame.font.SysFont("consolas", tam, bold=negrita)
        _FUENTES_TEXTO[clave] = fuente
    arte.texto(pantalla, fuente, contenido, x, y, color, anclaje)


def _panel(pantalla, rect, alpha=215, borde=None):
    arte.panel(pantalla, rect, (16, 14, 24, alpha), borde or (238, 196, 120), 2)


def _visible(x, ancho, cx):
    return x + ancho > cx - 80 and x < cx + ANCHO + 80


def _visible_pantalla(x, ancho):
    return x + ancho > -80 and x < ANCHO + 80


# ---------------------------------------------------------------------------
# Fondos
# ---------------------------------------------------------------------------

CIUDADES = {}
for _tema_nombre, _paleta in TEMAS.items():
    _azar = random.Random(sum(ord(c) for c in _tema_nombre) + 9)
    _edificios = []
    _x = -50
    while _x < 2600:
        _w = _azar.randint(55, 120)
        _h = _azar.randint(55, 180)
        _ventanas = []
        for _vx in range(10, max(12, _w - 10), 16):
            for _vy in range(10, max(12, _h - 10), 18):
                if _azar.random() < 0.5:
                    _ventanas.append((_vx, _vy, _azar.random()))
        _edificios.append((_x, _w, _h, _ventanas))
        _x += _w + _azar.randint(4, 18)
    CIUDADES[_tema_nombre] = _edificios


def _fondo(pantalla, mundo):
    tema = _tema(mundo)
    progreso = mundo.progreso()
    arriba = arte.mezclar(tema["cielo_alto"], (10, 8, 18), progreso * 0.5)
    medio = arte.mezclar(tema["cielo_medio"], (24, 18, 34), progreso * 0.5)
    abajo = arte.mezclar(tema["cielo_bajo"], (68, 36, 50), progreso * 0.5)

    bandas = 90
    for i in range(bandas):
        t = i / (bandas - 1)
        if t < 0.58:
            color = arte.mezclar(arriba, medio, t / 0.58)
        else:
            color = arte.mezclar(medio, abajo, (t - 0.58) / 0.42)
        pygame.draw.rect(pantalla, color, (0, i * ALTO // bandas, ANCHO, ALTO // bandas + 1))

    # Estrellas/luces de fondo
    if mundo.definicion.tema in ("marquesina", "funcion"):
        for i in range(22):
            sx = (i * 137 + 41) % ANCHO
            sy = 28 + (i * 53) % 210
            pygame.draw.rect(pantalla, (224, 214, 184), (sx, sy, 2, 2))

    # Ciudad con parallax
    factor = 0.24
    for x, w, h, ventanas in CIUDADES.get(mundo.definicion.tema, CIUDADES["tendedero"]):
        sx = round(x - mundo.cam_x * factor)
        if sx + w < -20 or sx > ANCHO + 20:
            continue
        sy = 490 - h
        pygame.draw.rect(pantalla, tema["lejano"], (sx, sy, w, h))
        pygame.draw.rect(pantalla, tema["edificio"], (sx, sy, w, 5))
        for vx, vy, umbral in ventanas:
            color = (236, 190, 108) if mundo.progreso() * 1.1 + 0.15 > umbral else tema["edificio"]
            pygame.draw.rect(pantalla, color, (sx + vx, sy + vy, 3, 4))

    # Motivos por tema
    tema_nombre = mundo.definicion.tema
    if tema_nombre == "tendedero":
        for i in range(4):
            y = 110 + i * 58
            x0 = -100 - (mundo.cam_x * 0.12) % 320
            pygame.draw.line(pantalla, (54, 68, 78), (x0, y), (x0 + 1600, y - 12), 2)
            for j in range(5):
                px = x0 + 90 + j * 210
                color = (58, 150, 142) if j % 2 == 0 else (196, 84, 72)
                pygame.draw.rect(pantalla, color, (px, y - 2, 22, 34))
                pygame.draw.line(pantalla, (54, 68, 78), (px + 6, y), (px + 6, y + 2), 1)
    elif tema_nombre == "rafagas":
        for i in range(3):
            y = 120 + i * 70
            x0 = -80 - (mundo.cam_x * 0.18) % 380
            pygame.draw.line(pantalla, (84, 56, 52), (x0, y), (x0 + 1700, y), 2)
            for j in range(7):
                px = x0 + 50 + j * 190
                color = (236, 178, 94) if j % 2 else (186, 76, 64)
                pygame.draw.line(pantalla, color, (px, y), (px + 26, y + 5), 4)
    elif tema_nombre in ("marquesina", "funcion"):
        for i in range(3):
            y = 96 + i * 66
            x0 = -60 - (mundo.cam_x * 0.22) % 360
            pygame.draw.line(pantalla, (64, 46, 42), (x0, y), (x0 + 1600, y), 2)
            for j in range(9):
                px = x0 + 30 + j * 170
                pygame.draw.circle(pantalla, (255, 214, 126) if j % 2 else (146, 82, 54), (px, y), 4)
    elif tema_nombre == "arena":
        # Cortinas del cine
        for x in (-40, 860):
            pygame.draw.rect(pantalla, (84, 28, 34), (x, 0, 100, 460))
            for i in range(12):
                pygame.draw.rect(pantalla, (132, 42, 44), (x + i * 9, 0, 5, 460))


# ---------------------------------------------------------------------------
# Nivel de campaña
# ---------------------------------------------------------------------------

def _techo(pantalla, plataforma, cx, tema):
    x, y, w, h = plataforma.rect
    if not _visible(x, w, cx):
        return
    sx = round(x - cx)
    pygame.draw.rect(pantalla, tema["lejano"], (sx, y, w, ALTO - y))
    pygame.draw.rect(pantalla, tema["techo"], (sx, y + 6, w, ALTO - y - 6))
    pygame.draw.rect(pantalla, tema["techo_luz"], (sx, y, w, 7))
    for fila, fy in enumerate(range(y + 16, ALTO, 18)):
        pygame.draw.line(pantalla, (70, 44, 40), (sx, fy), (sx + w, fy))
        desplazamiento = 0 if fila % 2 == 0 else 28
        for bx in range(-56 + desplazamiento, w, 56):
            pygame.draw.line(pantalla, (70, 44, 40), (sx + bx, fy), (sx + bx, fy + 18))
    pygame.draw.rect(pantalla, (54, 36, 34), (sx, y, 3, 60))
    pygame.draw.rect(pantalla, (54, 36, 34), (sx + w - 3, y, 3, 60))


def _toldo_movil(pantalla, plataforma, cx, tema, tiempo):
    x, y, w, h = plataforma.rect
    if not _visible(x, w, cx):
        return
    sx = round(x - cx)
    pygame.draw.line(pantalla, (70, 56, 46), (sx + 18, 0), (sx + 18, y - 2), 2)
    pygame.draw.line(pantalla, (70, 56, 46), (sx + w - 20, 0), (sx + w - 20, y - 2), 2)
    pygame.draw.rect(pantalla, (48, 40, 38), (sx - 2, y - 4, w + 4, 18))
    pygame.draw.rect(pantalla, tema["tela"], (sx, y, w, 13))
    pygame.draw.rect(pantalla, tema["tela_clara"], (sx, y, w, 4))
    for franja in range(sx, sx + w, 26):
        pygame.draw.rect(pantalla, tema["tela_clara"], (franja + 5, y + 5, 13, 3))
    for pico in range(sx, sx + w, 18):
        pygame.draw.polygon(pantalla, tema["tela"], ((pico, y + 13), (pico + 9, y + 13), (pico + 9, y + 21)))
    # Indicador de movimiento
    pygame.draw.rect(pantalla, (20, 18, 24), (sx + w // 2 - 12, y - 14, 24, 8))
    _texto(pantalla, "MÓVIL", sx + w // 2, y - 13, (242, 226, 193), 10, True, "centro_arriba")


def _banderin(pantalla, b, cx):
    if not _visible(b.x - 30, 50, cx):
        return
    x = round(b.x - cx)
    y = round(b.pie_y)
    pygame.draw.rect(pantalla, (54, 42, 42), (x - 3, y - 78, 5, 78))
    pygame.draw.rect(pantalla, (247, 196, 86) if b.activo else (120, 96, 84), (x - 6, y - 82, 11, 6))
    onda = math.sin(b.tiempo * 5.0) * 4
    color = (247, 196, 86) if b.activo else (120, 84, 80)
    pygame.draw.polygon(pantalla, color, ((x + 2, y - 74), (x + 40, y - 68 + onda), (x + 2, y - 48)))


def _meta(pantalla, meta, cx, tema):
    x, y, w, h = meta.rect
    if not _visible(x, w, cx):
        return
    sx = round(x - cx)
    color = tema["luz"]
    pygame.draw.rect(pantalla, (26, 22, 30), (sx - 8, y - 8, w + 16, h + 8))
    pygame.draw.rect(pantalla, tema["tela"], (sx, y, w, h))
    pygame.draw.rect(pantalla, color, (sx + 4, y + 4, w - 8, h - 8), 2)
    pygame.draw.rect(pantalla, (20, 18, 24), (sx + 8, y + 4, w - 16, 14))
    texto = "ARENA" if meta.tipo == "arena" else "SALIDA"
    _texto(pantalla, texto, sx + w // 2, y - 24, color, 12, True, "centro_arriba")


def _viento(pantalla, viento, cx, tema):
    z = viento.zona
    if not _visible(z.x, z.width, cx):
        return
    fase = viento.fase()
    color = {"calma": (90, 150, 120), "aviso": (238, 176, 76), "rafaga": (230, 92, 74)}[fase]
    # Postes y cintas en el borde izquierdo
    for lado in (z.x, z.x + z.width - 24):
        sx = round(lado - cx)
        pygame.draw.rect(pantalla, (76, 54, 44), (sx, 250, 4, 220))
        pygame.draw.rect(pantalla, (128, 88, 58), (sx - 3, 246, 10, 5))
    pygame.draw.line(pantalla, (84, 62, 50), (round(z.x - cx), 280),
                     (round(z.x + z.width - cx), 280), 2)
    for i in range(4):
        bx = round(z.x + 22 + i * (z.width - 50) / 4 - cx)
        if fase == "rafaga":
            pygame.draw.line(pantalla, color, (bx, 282), (bx - 28, 296), 5)
        elif fase == "aviso":
            pygame.draw.line(pantalla, color, (bx, 282), (bx + 16, 310), 5)
        else:
            pygame.draw.line(pantalla, color, (bx, 282), (bx + 3, 318), 5)
    _texto(pantalla, fase.upper(), round(z.centerx - cx), 232, color, 11, True, "centro_arriba")


def _motor(pantalla, motor, cx, tema):
    if motor is None:
        return
    x = round(motor.x - cx)
    if not _visible_pantalla(x - 30, 60):
        return
    pygame.draw.rect(pantalla, (44, 40, 44), (x - 22, motor.pie_y - 42, 44, 42))
    pygame.draw.rect(pantalla, (116, 124, 128), (x - 17, motor.pie_y - 37, 34, 30))
    pygame.draw.circle(pantalla, (70, 74, 78), (x, motor.pie_y - 21), 12)
    pygame.draw.circle(pantalla, tema["luz"] if motor.activo else (96, 80, 60),
                       (x, motor.pie_y - 21), 7)
    _texto(pantalla, "MOTOR", x, motor.pie_y - 50, tema["luz"], 10, True, "centro_arriba")
    if not motor.activo:
        px = round(motor.pared.x - cx)
        pygame.draw.rect(pantalla, (58, 46, 42), (px, motor.pared.y, motor.pared.w, motor.pared.h))
        pygame.draw.rect(pantalla, (184, 138, 72), (px + 3, motor.pared.y + 3, 5, motor.pared.h - 6))
        for y in range(motor.pared.y + 8, motor.pared.y + motor.pared.h, 16):
            pygame.draw.line(pantalla, (84, 60, 46), (px, y), (px + motor.pared.w, y), 2)


def _ventilador(pantalla, vent, cx, tema):
    if vent is None:
        return
    x = round(vent.x - cx)
    if not _visible_pantalla(x - 60, 120):
        return
    radio = 34
    pygame.draw.rect(pantalla, (44, 38, 40), (x - 40, vent.pie_y - 82, 80, 82))
    pygame.draw.circle(pantalla, (58, 52, 52), (x, vent.pie_y - 40), 36)
    giro = vent.tiempo if hasattr(vent, "tiempo") else 0
    if vent.apagado <= 0:
        color = (196, 204, 200)
        for i in range(4):
            a = math.radians(giro * 220 + i * 90)
            pygame.draw.polygon(
                pantalla, color,
                ((x, vent.pie_y - 40),
                 (x + math.cos(a - 0.3) * radio, vent.pie_y - 40 + math.sin(a - 0.3) * radio),
                 (x + math.cos(a + 0.3) * radio, vent.pie_y - 40 + math.sin(a + 0.3) * radio)),
            )
        pygame.draw.circle(pantalla, (140, 150, 148), (x, vent.pie_y - 40), 8)
    else:
        pygame.draw.circle(pantalla, (72, 96, 104), (x, vent.pie_y - 40), 26, 2)
        _texto(pantalla, "STOP", x, vent.pie_y - 68, (160, 220, 224), 11, True, "centro_arriba")
    _texto(pantalla, "E · VENTILADOR", x, vent.pie_y - 96, tema["luz"], 10, True, "centro_arriba")
    if vent.apagado <= 0:
        px = round(vent.pared.x - cx)
        pygame.draw.rect(pantalla, (50, 42, 46), (px - 3, vent.pared.y - 3, vent.pared.w + 6, vent.pared.h + 6))
        for y in range(vent.pared.y + 8, vent.pared.y + vent.pared.h, 12):
            pygame.draw.line(pantalla, (152, 144, 120), (px, y), (px + vent.pared.w, y), 2)


def _guante(pantalla, guante, cx, tema):
    if guante is None or guante.recogido:
        return
    x = round(guante.x - cx)
    if not _visible_pantalla(x - 20, 40):
        return
    tile = math.sin(guante.x * 0.1 + pygame.time.get_ticks() * 0.003) * 2
    y = guante.pie_y - 28 + tile
    pygame.draw.rect(pantalla, (30, 26, 34), (x - 9, y, 18, 18))
    pygame.draw.rect(pantalla, tema["luz"], (x - 6, y + 3, 12, 10))
    pygame.draw.rect(pantalla, (242, 222, 170), (x - 9, y + 12, 18, 3))
    _texto(pantalla, "E", x, y - 22, tema["luz"], 14, True, "centro_arriba")


def _decoraciones(pantalla, mundo, cx, tema):
    for signo in mundo.definicion.decoracion:
        x = signo["x"] - cx
        if x < -200 or x > ANCHO + 200:
            continue
        texto = signo.get("texto", "")
        if signo.get("tipo") == "sign":
            ancho = max(96, arte.fuente("chica").size(texto)[0] + 24)
            y = signo.get("y", 300)
            pygame.draw.rect(pantalla, (20, 18, 24), (x - ancho // 2, y, ancho, 28))
            pygame.draw.rect(pantalla, (92, 62, 42), (x - ancho // 2 + 3, y + 3, ancho - 6, 22))
            _texto(pantalla, texto, x, y + 7, (242, 226, 193), 12, True, "centro_arriba")
        else:
            _texto(pantalla, texto, x, signo.get("y", 330), tema["luz"], 22, True, "centro_arriba")


def _particulas(pantalla, mundo, cx):
    for p in mundo.particulas:
        if not _visible(round(p.x), 4, cx):
            continue
        tam = max(1, round(p.tamano * (p.vida / max(0.01, p.vida_inicial))))
        pygame.draw.rect(pantalla, p.color, (round(p.x - cx), round(p.y), tam, tam))
    for pulso in mundo.pulsos:
        radio = round(18 + pulso["tiempo"] * 220)
        x = round(pulso["x"] - cx)
        y = round(pulso["y"])
        pygame.draw.circle(pantalla, (140, 224, 230), (x, y), radio, 2)
        pygame.draw.circle(pantalla, (230, 250, 240), (x, y), max(4, radio // 3), 1)


def dibujar_nivel(pantalla, mundo):
    if mundo.definicion.tema == "andamios":
        from campana_arte_obra import dibujar_nivel_andamios
        dibujar_nivel_andamios(pantalla, mundo)
        return
    if mundo.definicion.tema == "vendaval":
        from campana_arte_vendaval import dibujar_nivel_vendaval
        dibujar_nivel_vendaval(pantalla, mundo)
        return
    if mundo.definicion.tema == "marquesina":
        from campana_arte_marquesina import dibujar_nivel_marquesina
        dibujar_nivel_marquesina(pantalla, mundo)
        return
    if mundo.definicion.tema == "funcion":
        from campana_arte_funcion import dibujar_nivel_funcion
        dibujar_nivel_funcion(pantalla, mundo)
        return
    tema = _tema(mundo)
    cx = round(mundo.cam_x)
    _fondo(pantalla, mundo)

    for plataforma in mundo.suelos:
        if plataforma.tipo != "toldo_movil" and plataforma.tipo != "arena":
            _techo(pantalla, plataforma, cx, tema)
    for plataforma in mundo.moviles:
        _toldo_movil(pantalla, plataforma, cx, tema, mundo.tiempo)

    for viento in mundo.vientos:
        _viento(pantalla, viento, cx, tema)
    for banderin in mundo.banderines:
        _banderin(pantalla, banderin, cx)
    if mundo.meta is not None:
        _meta(pantalla, mundo.meta, cx, tema)
    _guante(pantalla, mundo.guante_objeto, cx, tema)
    _motor(pantalla, mundo.motor, cx, tema)
    _ventilador(pantalla, mundo.ventilador, cx, tema)
    _decoraciones(pantalla, mundo, cx, tema)

    arte.dibujar_jugador(pantalla, mundo, cx)
    _particulas(pantalla, mundo, cx)
    _hud_nivel(pantalla, mundo)


def _hud_nivel(pantalla, mundo):
    tema = _tema(mundo)
    _panel(pantalla, (16, 14, 360, 62), 215)
    _texto(pantalla, f"{mundo.definicion.id_nivel} · {mundo.definicion.nombre.upper()}",
           28, 21, tema["luz"], 13, True)
    objetivo = mundo.definicion.objetivo
    if objetivo is not None:
        _texto(pantalla, f"OBJETIVO {objetivo:.0f} s", 28, 42, (242, 226, 193), 12)
    if mundo.definicion.guante is not None:
        _texto(pantalla, "GUANTE: E PULSO" if mundo.tiene_guante else "GUANTE: BÚSCALO",
               214, 42, (242, 226, 193), 12)

    _panel(pantalla, (760, 14, 184, 62), 215)
    _texto(pantalla, "TIEMPO", 852, 21, (242, 226, 193), 12, False, "centro_arriba")
    color = tema["luz"] if objetivo is None or mundo.tiempo <= objetivo else (244, 132, 92)
    _texto(pantalla, f"{mundo.tiempo:05.1f}", 852, 35, color, 20, True, "centro_arriba")
    if objetivo is not None:
        _texto(pantalla, f"/ {objetivo:.0f} s", 852, 56, (210, 200, 184), 11, False, "centro_arriba")

    if mundo.mensajes:
        mensaje = mundo.mensajes[-1]["texto"]
        ancho = max(180, arte.fuente("chica").size(mensaje)[0] + 36)
        _panel(pantalla, (ANCHO // 2 - ancho // 2, 86, ancho, 24), 210, (238, 196, 120))
        _texto(pantalla, mensaje, ANCHO // 2, 89, (242, 226, 193), 12, False, "centro_arriba")


# ---------------------------------------------------------------------------
# Menú y pantallas
# ---------------------------------------------------------------------------

def _fondo_menu(pantalla, progreso):
    tema = TEMAS["marquesina"]
    for i in range(90):
        t = i / 89
        color = arte.mezclar(tema["cielo_alto"], tema["cielo_bajo"], t)
        pygame.draw.rect(pantalla, color, (0, i * 6, ANCHO, 7))
    for i in range(28):
        x = (i * 137 + 31) % ANCHO
        y = 24 + (i * 43) % 230
        pygame.draw.rect(pantalla, (230, 216, 184), (x, y, 2, 2))
    for i in range(7):
        x = -20 + i * 160
        h = 95 + (i * 37) % 95
        pygame.draw.rect(pantalla, (38, 26, 44), (x, 470 - h, 120, h))
        pygame.draw.rect(pantalla, (84, 52, 62), (x, 470 - h, 120, 5))
        for j in range(4):
            pygame.draw.rect(pantalla, (238, 190, 108) if j % 2 == 0 else (96, 60, 64),
                             (x + 16 + j * 22, 468 - h + 20, 3, 4))
    pygame.draw.rect(pantalla, (54, 36, 38), (0, 470, ANCHO, 70))
    pygame.draw.rect(pantalla, (124, 74, 54), (0, 470, ANCHO, 5))
    for i in range(20):
        pygame.draw.rect(pantalla, (78, 50, 42), (i * 50, 470, 48, 70), 1)


def _focos(pantalla, progreso, x, y, tam=18, separacion=42):
    for i in range(campana.TOTAL):
        encendido = i < progreso
        px = x + i * separacion
        pygame.draw.circle(pantalla, (38, 28, 34), (px, y), tam // 2 + 5)
        pygame.draw.circle(pantalla, (247, 196, 86) if encendido else (78, 62, 64), (px, y), tam // 2)
        if encendido:
            pygame.draw.circle(pantalla, (255, 238, 184), (px, y), max(2, tam // 5))
    _texto(pantalla, f"{progreso}/{campana.TOTAL}", x + 5 * separacion + 8, y - 10,
           (242, 226, 193), 15, True)


def dibujar_menu(pantalla, guardado, opciones, seleccion, aviso_guardado=False):
    _fondo_menu(pantalla, guardado.progreso())
    _texto(pantalla, "AZOTEAS DE LEÓN", ANCHO // 2, 72, (247, 196, 86), 54, True, "centro_arriba")
    _texto(pantalla, "MUNDO 1 · UNA SOLA DIFICULTAD", ANCHO // 2, 124, (242, 226, 193), 15, False, "centro_arriba")
    _focos(pantalla, guardado.progreso(), 345, 166, 18, 42)

    ancho_panel = 430
    alto_panel = 50 + len(opciones) * 43
    top = 210
    _panel(pantalla, (ANCHO // 2 - ancho_panel // 2, top, ancho_panel, alto_panel), 225, (238, 196, 120))
    for i, etiqueta in enumerate(opciones):
        y = top + 18 + i * 43
        color = (255, 226, 150) if i == seleccion else (242, 226, 193)
        if i == seleccion:
            pygame.draw.polygon(pantalla, (247, 196, 86),
                                ((ANCHO // 2 - 170, y + 10), (ANCHO // 2 - 154, y + 2),
                                 (ANCHO // 2 - 154, y + 18)))
        _texto(pantalla, etiqueta, ANCHO // 2, y, color, 20, True, "centro_arriba")
    _texto(pantalla, "↑ ↓ MOVER · ENTER/ESPACIO ELEGIR", ANCHO // 2, 470, (224, 210, 186), 12, False, "centro_arriba")

    if aviso_guardado:
        _panel(pantalla, (110, 436, 740, 28), 235, (238, 120, 80))
        _texto(pantalla,
               "AVISO: no se pudo guardar en disco; el progreso solo se conservará durante esta sesión.",
               ANCHO // 2, 442, (255, 190, 140), 11, True, "centro_arriba")

    etiqueta_ruta = guardado.etiqueta_guardado()
    if len(etiqueta_ruta) > 108:
        etiqueta_ruta = etiqueta_ruta[:105] + "..."
    color_ruta = (238, 164, 112) if guardado.solo_sesion else (198, 190, 176)
    _texto(pantalla, etiqueta_ruta, ANCHO // 2, 490, color_ruta, 9, False, "centro_arriba")


def _estado_nivel(guardado, indice):
    if guardado.esta_completado(indice):
        return "COMPLETADO"
    if guardado.desbloqueado(indice):
        return "DISPONIBLE"
    return "BLOQUEADO"


def dibujar_selector(pantalla, guardado, seleccion):
    _fondo_menu(pantalla, guardado.progreso())
    _texto(pantalla, "NIVELES", ANCHO // 2, 44, (247, 196, 86), 38, True, "centro_arriba")
    _focos(pantalla, guardado.progreso(), 345, 92, 14, 42)
    _panel(pantalla, (92, 130, 776, 350), 228, (238, 196, 120))
    for i, info in enumerate(campana.NIVELES):
        y = 146 + i * 62
        desbloqueado = guardado.desbloqueado(info.indice)
        color = (255, 226, 150) if i == seleccion else ((242, 226, 193) if desbloqueado else (118, 106, 108))
        if i == seleccion:
            pygame.draw.rect(pantalla, (54, 40, 44), (110, y - 3, 740, 54))
        _texto(pantalla, info.id, 126, y + 7, color, 15, True)
        _texto(pantalla, info.nombre, 196, y + 5, color, 16, True)
        estado = _estado_nivel(guardado, info.indice)
        _texto(pantalla, estado, 900, y + 7, (247, 196, 86) if estado == "COMPLETADO" else color,
               12, True, "derecha")
        objetivo = "" if info.objetivo is None else f"objetivo {info.objetivo:.0f} s"
        mejor = guardado.mejor_tiempo(info.indice)
        detalle = objetivo + (f" · mejor {mejor:.1f} s" if mejor is not None else "")
        _texto(pantalla, detalle, 196, y + 30, color, 11)
    _texto(pantalla, "ENTER: JUGAR · ESC: VOLVER", ANCHO // 2, 500, (224, 210, 186), 12, False, "centro_arriba")


def dibujar_ajustes(pantalla, guardado, seleccion):
    _fondo_menu(pantalla, guardado.progreso())
    _texto(pantalla, "AJUSTES", ANCHO // 2, 50, (247, 196, 86), 38, True, "centro_arriba")
    _panel(pantalla, (210, 118, 540, 360), 230, (238, 196, 120))
    opciones = (
        ("MÚSICA", f"{guardado.ajustes['musica'] * 10:.0f}/10"),
        ("EFECTOS", f"{guardado.ajustes['efectos'] * 10:.0f}/10"),
        ("PANTALLA COMPLETA", "SÍ" if guardado.ajustes["pantalla_completa"] else "NO"),
        ("CONTROLES", "VER"),
        ("VOLVER", ""),
    )
    for i, (nombre, valor) in enumerate(opciones):
        y = 146 + i * 52
        color = (255, 226, 150) if i == seleccion else (242, 226, 193)
        if i == seleccion:
            pygame.draw.rect(pantalla, (54, 40, 44), (232, y - 4, 496, 44))
        _texto(pantalla, nombre, 252, y + 5, color, 16, True)
        _texto(pantalla, valor, 690, y + 5, color, 16, True, "derecha")
        if i in (0, 1):
            valor_num = guardado.ajustes["musica"] if i == 0 else guardado.ajustes["efectos"]
            for j in range(10):
                px = 360 + j * 22
                pygame.draw.rect(pantalla, (54, 44, 48), (px, y + 8, 18, 10))
                if j < round(valor_num * 10):
                    pygame.draw.rect(pantalla, (247, 196, 86), (px, y + 8, 18, 10))
    _texto(pantalla, "↑ ↓ ELEGIR · ← → CAMBIAR · ENTER: ACTIVAR · ESC: VOLVER",
           ANCHO // 2, 500, (224, 210, 186), 11, False, "centro_arriba")


def dibujar_controles(pantalla):
    _fondo_menu(pantalla, 0)
    _texto(pantalla, "CONTROLES", ANCHO // 2, 50, (247, 196, 86), 38, True, "centro_arriba")
    _panel(pantalla, (176, 116, 608, 368), 230, (238, 196, 120))
    lineas = (
        "← →  o  A D      MOVER / TOMAR CARRERA",
        "ESPACIO           SALTAR (toque bajo, mantener alto)",
        "E                  PULSO DEL GUANTE (en 1-5)",
        "R                  VOLVER AL ÚLTIMO BANDERÍN",
        "ESC                PAUSA",
        "ENTER / ESPACIO    CONFIRMAR EN MENÚS",
        "↑ ↓ / ← →          MOVERSE EN MENÚS Y AJUSTES",
    )
    for i, linea in enumerate(lineas):
        _texto(pantalla, linea, ANCHO // 2, 146 + i * 38, (242, 226, 193), 14, False, "centro_arriba")
    _texto(pantalla, "ESC o ENTER: VOLVER", ANCHO // 2, 446, (224, 210, 186), 12, False, "centro_arriba")


def dibujar_pausa(pantalla, opciones, seleccion, titulo="PAUSA"):
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((10, 8, 14, 195))
    pantalla.blit(velo, (0, 0))
    alto = 120 + len(opciones) * 44
    _panel(pantalla, (270, 100, 420, alto), 240, (238, 196, 120))
    _texto(pantalla, titulo, ANCHO // 2, 118, (247, 196, 86), 34, True, "centro_arriba")
    for i, etiqueta in enumerate(opciones):
        y = 180 + i * 44
        color = (255, 226, 150) if i == seleccion else (242, 226, 193)
        if i == seleccion:
            pygame.draw.polygon(pantalla, (247, 196, 86),
                                ((ANCHO // 2 - 150, y + 12), (ANCHO // 2 - 136, y + 4),
                                 (ANCHO // 2 - 136, y + 20)))
        _texto(pantalla, etiqueta, ANCHO // 2, y, color, 18, True, "centro_arriba")


def dibujar_resultado(pantalla, datos, opciones, seleccion):
    _fondo_menu(pantalla, datos["progreso"])
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((10, 8, 14, 110))
    pantalla.blit(velo, (0, 0))
    _panel(pantalla, (188, 84, 584, 394), 242, (247, 196, 86))
    _texto(pantalla, datos["titulo"], ANCHO // 2, 102, (247, 196, 86), 38, True, "centro_arriba")
    _texto(pantalla, f"{datos['id']} · {datos['nombre'].upper()}", ANCHO // 2, 152,
           (242, 226, 193), 14, True, "centro_arriba")

    _texto(pantalla, "TIEMPO", 286, 196, (242, 226, 193), 13)
    _texto(pantalla, f"{datos['tiempo']:.1f} s", 680, 188, (247, 196, 86), 26, True, "derecha")
    if datos["objetivo"] is not None:
        _texto(pantalla, "OBJETIVO", 286, 230, (242, 226, 193), 13)
        estado = "CUMPLIDO" if datos["tiempo"] <= datos["objetivo"] else "SUPERADO"
        _texto(pantalla, f"{datos['objetivo']:.0f} s · {estado}", 680, 228,
               (150, 220, 170) if estado == "CUMPLIDO" else (238, 164, 112), 16, True, "derecha")
    _texto(pantalla, "MEJOR", 286, 264, (242, 226, 193), 13)
    _texto(pantalla, f"{datos['mejor']:.1f} s", 680, 260, (242, 226, 193), 18, True, "derecha")
    if datos.get("engranes") is not None:
        _texto(pantalla, "ENGRANES", 286, 296, (242, 226, 193), 13)
        _texto(pantalla, f"{datos['engranes']}/{datos['engranes_total']} · RUTA {datos['ruta']}",
               680, 294, (242, 226, 193), 15, True, "derecha")
    pygame.draw.line(pantalla, (90, 70, 54), (250, 330), (710, 330), 2)
    for i, etiqueta in enumerate(opciones):
        y = 348 + i * 34
        color = (255, 226, 150) if i == seleccion else (242, 226, 193)
        if i == seleccion:
            pygame.draw.polygon(pantalla, (247, 196, 86),
                                ((ANCHO // 2 - 130, y + 10), (ANCHO // 2 - 116, y + 3),
                                 (ANCHO // 2 - 116, y + 17)))
        _texto(pantalla, etiqueta, ANCHO // 2, y, color, 16, True, "centro_arriba")
    if datos.get("aviso_guardado"):
        _panel(pantalla, (120, 484, 720, 30), 235, (238, 120, 80))
        _texto(pantalla,
               "AVISO: no se pudo guardar en disco; el progreso solo se conservará durante esta sesión.",
               ANCHO // 2, 491, (255, 190, 140), 11, True, "centro_arriba")


def dibujar_cierre(pantalla, seleccion):
    _fondo_menu(pantalla, 5)
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((6, 6, 12, 155))
    pantalla.blit(velo, (0, 0))
    _texto(pantalla, "Continuará", ANCHO // 2, 150, (247, 196, 86), 54, True, "centro_arriba")
    _texto(pantalla, "Función de cine en construcción", ANCHO // 2, 232,
           (242, 226, 193), 24, False, "centro_arriba")
    opciones = ["Volver al menú principal"]
    for i, etiqueta in enumerate(opciones):
        y = 350
        color = (255, 226, 150)
        _panel(pantalla, (ANCHO // 2 - 210, y - 12, 420, 50), 200, (238, 196, 120))
        pygame.draw.polygon(pantalla, (247, 196, 86),
                            ((ANCHO // 2 - 172, y + 13), (ANCHO // 2 - 156, y + 4),
                             (ANCHO // 2 - 156, y + 22)))
        _texto(pantalla, etiqueta, ANCHO // 2, y, color, 18, True, "centro_arriba")


# ---------------------------------------------------------------------------
# Jefe
# ---------------------------------------------------------------------------

def dibujar_jefe(pantalla, combate, derrota=False, seleccion=0):
    from campana_arte_centinela import dibujar_centinela
    dibujar_centinela(pantalla, combate, derrota, seleccion)
    return
    tema = TEMAS["arena"]
    for i in range(90):
        t = i / 89
        pygame.draw.rect(pantalla, arte.mezclar(tema["cielo_alto"], tema["cielo_bajo"], t),
                         (0, i * 6, ANCHO, 7))
    for i in range(12):
        pygame.draw.rect(pantalla, (34, 22, 28), (i * 86 - 20, 400, 60, 60))
        pygame.draw.rect(pantalla, (72, 38, 40), (i * 86 - 16, 400, 52, 8))
    pygame.draw.rect(pantalla, (24, 18, 22), (0, 460, ANCHO, 80))
    pygame.draw.rect(pantalla, (126, 70, 48), (0, 460, ANCHO, 6))

    # Cintas de aviso
    for i in range(4):
        x = 80 + i * 150
        pygame.draw.line(pantalla, (84, 56, 52), (x, 120), (x + 70, 120), 2)
        color = (232, 92, 72) if combate.rafaga else (232, 178, 96)
        for j in range(3):
            pygame.draw.line(pantalla, color, (x + 8 + j * 12, 120),
                             (x + 8 + j * 12 + 8, 150), 4)

    # Ventilador del cine
    bx, by = 858, 312
    pygame.draw.rect(pantalla, (44, 30, 34), (bx - 54, 240, 108, 220))
    pygame.draw.circle(pantalla, (30, 24, 28), (bx, by), 62)
    pygame.draw.circle(pantalla, (92, 62, 52), (bx, by), 55, 3)
    if not combate.rafaga:
        for i in range(5):
            a = math.radians(combate.tiempo * 120 + i * 72)
            pygame.draw.polygon(
                pantalla, (144, 112, 80),
                ((bx, by), (bx + math.cos(a - 0.35) * 50, by + math.sin(a - 0.35) * 50),
                 (bx + math.cos(a + 0.35) * 50, by + math.sin(a + 0.35) * 50)),
            )
    else:
        for i in range(6):
            a = math.radians(combate.tiempo * 620 + i * 60)
            pygame.draw.line(pantalla, (232, 140, 96),
                             (bx + math.cos(a) * 45, by + math.sin(a) * 45),
                             (bx + math.cos(a) * 64, by + math.sin(a) * 64), 4)
    pygame.draw.circle(pantalla, (220, 190, 130), (bx, by), 12)
    _texto(pantalla, "EL VENTILADOR DEL CINE", 480, 96, (247, 196, 86), 20, True, "centro_arriba")

    # Conector
    c = combate.conector if hasattr(combate, "conector") else None
    if c is None:
        import jefe
        c = jefe.CONECTOR
    pygame.draw.rect(pantalla, (42, 34, 36), (c.x, c.y + 12, c.w, c.h))
    pygame.draw.rect(pantalla, (120, 100, 80), (c.x + 4, c.y + 16, c.w - 8, c.h - 8))
    pygame.draw.circle(pantalla, (70, 160, 150), (c.centerx, c.centery), 12)
    if combate.senal_visible():
        brillo = 8 + int(4 * math.sin(combate.parpadeo_conector))
        pygame.draw.circle(pantalla, (150, 255, 220), (c.centerx, c.centery), 18 + brillo, 2)
        _texto(pantalla, "E · PULSA", c.centerx, c.y - 30, (180, 255, 220), 14, True, "centro_arriba")

    arte.dibujar_jugador(pantalla, combate, 0)

    _panel(pantalla, (16, 14, 330, 58), 215)
    _texto(pantalla, "COMBATE · 45 s", 30, 22, (242, 226, 193), 13, True)
    _texto(pantalla, f"ACERTADOS {combate.aciertos}/3", 30, 42, (247, 196, 86), 16, True)
    _panel(pantalla, (700, 14, 244, 58), 215)
    _texto(pantalla, "TIEMPO", 740, 22, (242, 226, 193), 12)
    restante = max(0.0, 45.0 - combate.tiempo)
    _texto(pantalla, f"{restante:04.1f} s", 940, 19, (247, 196, 86), 19, True, "derecha")
    for i in range(3):
        color = (247, 196, 86) if i < combate.aciertos else (80, 62, 64)
        pygame.draw.circle(pantalla, color, (930 - i * 18, 52), 5)
    _texto(pantalla, "CINTAS = RÁFAGAS", 820, 82, (230, 174, 112), 11, False, "centro_arriba")

    if derrota:
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((10, 8, 14, 205))
        pantalla.blit(velo, (0, 0))
        _panel(pantalla, (250, 150, 460, 250), 242, (247, 196, 86))
        _texto(pantalla, "SE ACABÓ EL TIEMPO", ANCHO // 2, 176, (247, 196, 86), 27, True, "centro_arriba")
        _texto(pantalla, "El ventilador resistió", ANCHO // 2, 220, (242, 226, 193), 15, False, "centro_arriba")
        for i, etiqueta in enumerate(("REINTENTAR", "MENÚ")):
            y = 276 + i * 44
            color = (255, 226, 150) if i == seleccion else (242, 226, 193)
            if i == seleccion:
                pygame.draw.polygon(pantalla, (247, 196, 86),
                                    ((ANCHO // 2 - 120, y + 12), (ANCHO // 2 - 106, y + 4),
                                     (ANCHO // 2 - 106, y + 20)))
            _texto(pantalla, etiqueta, ANCHO // 2, y, color, 18, True, "centro_arriba")
