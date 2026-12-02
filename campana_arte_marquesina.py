"""Arte de 1-4 «Luces de Marquesina»: noche, neón y cables."""

import math

import pygame

import arte
import campana_arte as base
import campana_arte_obra as obra
import campana_arte_vendaval as vendaval
from campana_mecanicas import CornisaFragil

ANCHO = base.ANCHO
ALTO = base.ALTO

NOCHE_ALTA = (16, 18, 42)
NOCHE_MEDIA = (44, 38, 82)
NOCHE_BAJA = (126, 70, 92)
NEON_ROSA = (244, 92, 170)
NEON_CIAN = (80, 228, 240)
NEON_AMARILLO = (255, 214, 104)
NEON_VERDE = (94, 234, 178)
LADRILLO = (88, 58, 62)
LADRILLO_LUZ = (148, 90, 78)
CREMA = (250, 232, 200)
TINTA = (18, 12, 22)
CABLE = (70, 70, 88)
CABLE_LUZ = (224, 246, 255)


def _txt(pantalla, texto, x, y, color, tam=12, negrita=False, anclaje="topleft"):
    base._texto(pantalla, texto, x, y, color, tam, negrita, anclaje)


def _panel(pantalla, rect, alpha=220, borde=None):
    base._panel(pantalla, rect, alpha, borde or NEON_AMARILLO)


def _visible(x, ancho):
    return x + ancho > -100 and x < ANCHO + 100


def _fondo(pantalla, mundo):
    for i in range(90):
        t = i / 89
        color = arte.mezclar(NOCHE_ALTA, NOCHE_MEDIA, t * 2) if t < 0.5 else arte.mezclar(
            NOCHE_MEDIA, NOCHE_BAJA, (t - 0.5) * 2)
        pygame.draw.rect(pantalla, color, (0, i * 6, ANCHO, 7))
    cx = mundo.cam_x
    pygame.draw.circle(pantalla, (236, 220, 184), (150 - int(cx * 0.02) % 80, 96), 28)
    pygame.draw.circle(pantalla, NOCHE_MEDIA, (150 - int(cx * 0.02) % 80, 92), 24)
    for i in range(50):
        x = int((i * 211 - cx * 0.04) % 1100) - 70
        y = 45 + (i * 73) % 130
        color = NEON_AMARILLO if i % 5 == 0 else (180, 190, 220)
        pygame.draw.rect(pantalla, color, (x, y, 2, 2))
    for i in range(14):
        x = int((-120 + i * 126 - cx * 0.18) % 1900) - 120
        h = 110 + (i * 71) % 150
        pygame.draw.rect(pantalla, (34, 28, 54), (x, 440 - h, 114, h + 100))
        pygame.draw.rect(pantalla, (74, 54, 72), (x, 440 - h, 114, 4))
        if i % 3 == 0:
            _txt(pantalla, ("CINE", "TEATRO", "HOTEL")[i % 3], x + 57, 440 - h - 22,
                 NEON_ROSA if i % 2 == 0 else NEON_CIAN, 11, True, "centro_arriba")
    # Cables de fondo.
    for i in range(4):
        y = 180 + i * 38
        puntos = []
        for k in range(26):
            t = k / 25
            x = -60 + t * (ANCHO + 120)
            y2 = y + math.sin(t * 8 + i + mundo.tiempo * 1.8) * 3
            puntos.append((x, y2))
        pygame.draw.lines(pantalla, (48, 40, 58), False, puntos, 2)


def _marquesina(pantalla, p, cx, mundo):
    x = p.rect.x - cx
    y = p.rect.y
    w = p.rect.width
    if not _visible(x, w):
        return
    pygame.draw.rect(pantalla, (26, 18, 26), (x - 2, y + 8, w + 4, 16))
    pygame.draw.rect(pantalla, (72, 46, 54), (x, y, w, 16))
    pygame.draw.rect(pantalla, NEON_AMARILLO, (x, y, w, 3))
    for bx in range(p.rect.x + 10, p.rect.x + w, 28):
        color = NEON_AMARILLO if (bx // 28 + int(mundo.tiempo * 2)) % 2 == 0 else (156, 118, 54)
        pygame.draw.circle(pantalla, color, (bx - cx, y + 6), 2)
    pygame.draw.rect(pantalla, (48, 32, 44), (x, y + 16, w, 10))
    if p.rect.height > 40:
        pygame.draw.rect(pantalla, (58, 38, 46), (x + 8, y + 16, w - 16, 26))


def _toldo(pantalla, toldo, cx, mundo):
    x = toldo.rect.x - cx
    y = toldo.rect.y
    w = toldo.rect.width
    if not _visible(x, w):
        return
    pygame.draw.polygon(pantalla, (30, 22, 34),
                        ((x - 12, y - 4), (x + w + 12, y - 4),
                         (x + w + 2, y + 16), (x - 2, y + 16)))
    pygame.draw.polygon(pantalla, (180, 70, 90),
                        ((x - 10, y - 6), (x + w + 10, y - 6),
                         (x + w, y + 8), (x, y + 8)))
    pygame.draw.rect(pantalla, (92, 44, 58), (x, y + 8, w, 8))
    for bx in range(x + 8, x + w, 22):
        color = NEON_AMARILLO if (bx + int(mundo.tiempo * 6)) % 3 else (150, 112, 60)
        pygame.draw.circle(pantalla, color, (bx, y + 16), 2)


def _cable(pantalla, cable, cx, mundo):
    x = cable.zona.x - cx
    if not _visible(x - 40, cable.zona.width + 80):
        return
    fase = cable.fase()
    y = cable.zona.centery
    for term in cable.terminales:
        tx = term.x - cx
        pygame.draw.rect(pantalla, CABLE, (tx, term.y - 8, term.width, term.height + 8))
        pygame.draw.rect(pantalla, (130, 130, 150), (tx + 2, term.y, term.width - 4, 5))
        pygame.draw.circle(pantalla, (240, 206, 100), (tx + term.width // 2, term.y), 4)
    if fase == "apagado":
        color = (100, 90, 110)
        pygame.draw.line(pantalla, color, (cable.zona.left - cx, y),
                         (cable.zona.right - cx, y), 2)
        _txt(pantalla, "CABLE · APAGADO", cable.zona.centerx - cx, y - 44, (164, 154, 174),
             9, True, "centro_arriba")
    elif fase == "aviso":
        pygame.draw.line(pantalla, (150, 128, 62), (cable.zona.left - cx, y),
                         (cable.zona.right - cx, y), 2)
        for term in cable.terminales:
            tx = term.x - cx + term.width // 2
            for i in range(5):
                a = math.radians(i * 72 + mundo.tiempo * 120)
                pygame.draw.line(pantalla, NEON_AMARILLO, (tx, term.y),
                                 (tx + math.cos(a) * 8, term.y + math.sin(a) * 8), 1)
        _txt(pantalla, "AVISO · CHISPAS", cable.zona.centerx - cx, y - 42,
             NEON_AMARILLO, 9, True, "centro_arriba")
    else:
        pygame.draw.line(pantalla, CABLE_LUZ, (cable.zona.left - cx, y),
                         (cable.zona.right - cx, y), 2)
        puntos = []
        for i in range(9):
            t = i / 8
            px = cable.zona.left - cx + t * cable.zona.width
            py = y + (8 if i % 2 else -8) + math.sin(mundo.tiempo * 30 + i) * 3
            puntos.append((px, py))
        pygame.draw.lines(pantalla, NEON_CIAN, False, puntos, 4)
        pygame.draw.lines(pantalla, CABLE_LUZ, False, puntos, 1)
        _txt(pantalla, "CABLE · ENCENDIDO", cable.zona.centerx - cx, y - 42,
             NEON_CIAN, 9, True, "centro_arriba")


def _cine(pantalla, meta, cx):
    x = meta.rect.x - cx
    y = meta.rect.y
    if not _visible(x - 30, meta.rect.width + 60):
        return
    pygame.draw.rect(pantalla, (30, 18, 28), (x - 22, y - 12, meta.rect.width + 44, meta.rect.height + 24))
    pygame.draw.rect(pantalla, (70, 40, 48), (x - 14, y - 4, meta.rect.width + 28, meta.rect.height + 12))
    pygame.draw.rect(pantalla, NEON_ROSA, (x - 6, y + 2, meta.rect.width + 12, 4))
    for i in range(8):
        pygame.draw.circle(pantalla, NEON_AMARILLO, (x - 6 + i * 12, y - 4), 2)
    pygame.draw.rect(pantalla, (224, 164, 90), (x + 4, y + 12, meta.rect.width - 8, meta.rect.height - 18))
    pygame.draw.rect(pantalla, (44, 26, 30), (x + meta.rect.width // 2 - 10, y + 18, 20, meta.rect.height - 24))
    _txt(pantalla, "CINE", x + meta.rect.width // 2, y - 34, NEON_AMARILLO, 16, True, "centro_arriba")


def _hud(pantalla, mundo):
    _panel(pantalla, (14, 12, 392, 70), 225)
    _txt(pantalla, f"{mundo.definicion.id_nivel} · {mundo.definicion.nombre.upper()}",
         26, 19, NEON_AMARILLO, 13, True)
    _txt(pantalla, f"OBJETIVO {mundo.definicion.objetivo:.0f} s", 26, 38, CREMA, 11)
    _txt(pantalla, "BATERÍA" if mundo.tiene_bateria else "SIN CARGA", 26, 55,
         NEON_VERDE if mundo.tiene_bateria else (184, 170, 160), 10, True)
    _txt(pantalla, f"ENGRANES {mundo.engranes_recogidos}/{mundo.engranes_total}",
         180, 55, NEON_AMARILLO, 10, True)
    cerca = None
    for cable in mundo.cables:
        if abs(cable.zona.centerx - mundo.jugador.rect.centerx) < 260:
            cerca = cable
            break
    if cerca is not None:
        fase = cerca.fase()
        color = {"apagado": (154, 154, 170), "aviso": NEON_AMARILLO,
                 "encendido": NEON_CIAN}[fase]
        _panel(pantalla, (14, 90, 392, 24), 215, color)
        _txt(pantalla, f"CABLE: {fase.upper()}", 26, 95, color, 11, True)
    _panel(pantalla, (774, 12, 172, 70), 225)
    _txt(pantalla, "TIEMPO", 860, 19, CREMA, 11, False, "centro_arriba")
    _txt(pantalla, f"{mundo.tiempo:05.1f}", 860, 32, NEON_AMARILLO, 20, True, "centro_arriba")
    _txt(pantalla, f"/ {mundo.definicion.objetivo:.0f} s", 860, 56, (206, 190, 180), 10,
         False, "centro_arriba")
    if mundo.mensajes:
        texto = mundo.mensajes[-1]["texto"]
        ancho = max(220, base.arte.fuente("chica").size(texto)[0] + 36)
        _panel(pantalla, (ANCHO // 2 - ancho // 2, 128, ancho, 24), 220, NEON_ROSA)
        _txt(pantalla, texto, ANCHO // 2, 132, CREMA, 11, False, "centro_arriba")


def dibujar_nivel_marquesina(pantalla, mundo):
    cx = round(mundo.cam_x)
    _fondo(pantalla, mundo)
    for suelo in mundo.suelos:
        if isinstance(suelo, CornisaFragil):
            continue
        _marquesina(pantalla, suelo, cx, mundo)
    for movil in mundo.moviles:
        _toldo(pantalla, movil, cx, mundo)
    for toldo in mundo.suelos:
        if toldo.tipo == "toldo":
            _toldo(pantalla, toldo, cx, mundo)
    for ducto in mundo.ductos:
        obra._ducto(pantalla, ducto, cx, 0)
    for tabique in mundo.techos:
        tx = tabique.rect.x - cx
        ty = tabique.rect.y
        if _visible(tx, tabique.rect.width):
            pygame.draw.rect(pantalla, (58, 34, 42), (tx, ty, tabique.rect.width, tabique.rect.height))
            pygame.draw.line(pantalla, NEON_ROSA, (tx + 6, ty + 4), (tx + tabique.rect.width - 6, ty + 4), 2)
            _txt(pantalla, "TABIQUE · ATAJO", tx + tabique.rect.width // 2, ty - 18,
                 NEON_ROSA, 8, True, "centro_arriba")
    for cornisa in mundo.cornisas:
        vendaval._cornisa(pantalla, cornisa, cx, mundo)
    for cable in mundo.cables:
        _cable(pantalla, cable, cx, mundo)
    for viento in mundo.vientos_vendaval:
        vendaval._viento(pantalla, viento, cx, mundo)
    for caja in mundo.cajas:
        vendaval._caja(pantalla, caja, cx)
    for bateria in mundo.baterias:
        vendaval._bateria(pantalla, bateria, cx)
    for engrane in mundo.engranes_sueltos:
        vendaval._engrane(pantalla, engrane, cx)
    for enemigo in mundo.enemigos:
        if enemigo.tipo == "inspeccion":
            vendaval._dron(pantalla, enemigo, cx)
        elif enemigo.tipo == "limpieza":
            obra._dron_limpieza(pantalla, enemigo, cx, 0)
        elif enemigo.tipo == "robot":
            obra._robot(pantalla, enemigo, cx, 0)
    for banderin in mundo.banderines:
        vendaval._banderin(pantalla, banderin, cx)
    if mundo.meta is not None:
        _cine(pantalla, mundo.meta, cx)
    for signo in mundo.definicion.decoracion:
        x = signo.get("x", 0) - cx
        if -180 < x < ANCHO + 180:
            texto = signo.get("texto", "")
            color = NEON_ROSA if signo.get("tipo") == "sign" else NEON_AMARILLO
            _txt(pantalla, texto, x, signo.get("y", 280), color, 12 if signo.get("tipo") == "sign" else 18,
                 True, "centro_arriba")
    arte.dibujar_jugador(pantalla, mundo, cx)
    vendaval._particulas(pantalla, mundo, cx)
    _hud(pantalla, mundo)
