"""Arte de 1-3 «Cables y Vendaval».

Atardecer de León, antenas, cables que vibran, tinacos, chimeneas, cornisas
de madera y cintas de viento. Todo se dibuja con primitivas; no hay imágenes.
"""

import math

import pygame

import arte
import campana_arte as base
from campana_mecanicas import CornisaFragil

ANCHO = base.ANCHO
ALTO = base.ALTO

CIELO_ALTO = (42, 28, 58)
CIELO_MEDIO = (122, 60, 82)
CIELO_BAJO = (242, 150, 92)
SOL = (255, 206, 132)
LEJOS = (62, 44, 64)
EDIFICIO = (82, 58, 72)
EDIFICIO_LUZ = (122, 78, 78)
AZOTEA = (86, 66, 70)
AZOTEA_LUZ = (148, 104, 92)
MADERA = (126, 82, 54)
MADERA_LUZ = (186, 128, 74)
MADERA_OSCURA = (72, 48, 36)
METAL = (102, 104, 112)
METAL_LUZ = (176, 180, 184)
TINACO = (76, 100, 118)
TINACO_LUZ = (152, 188, 200)
LADRILLO = (130, 66, 56)
LADRILLO_LUZ = (194, 112, 82)
ROJO = (226, 82, 72)
TURQUESA = (74, 214, 206)
CALMA = (146, 194, 172)
AVISO = (244, 186, 78)
TINTA = (22, 16, 24)
CREMA = (244, 224, 190)
SOMBRA = (34, 22, 30)


def _txt(pantalla, texto, x, y, color, tam=12, negrita=False, anclaje="topleft"):
    base._texto(pantalla, texto, x, y, color, tam, negrita, anclaje)


def _panel(pantalla, rect, alpha=215, borde=None):
    base._panel(pantalla, rect, alpha, borde or CREMA)


def _visible_screen(x, ancho):
    return x + ancho > -100 and x < ANCHO + 100


def _fondo(pantalla, mundo):
    for i in range(90):
        t = i / 89
        if t < 0.55:
            color = arte.mezclar(CIELO_ALTO, CIELO_MEDIO, t / 0.55)
        else:
            color = arte.mezclar(CIELO_MEDIO, CIELO_BAJO, (t - 0.55) / 0.45)
        pygame.draw.rect(pantalla, color, (0, i * 6, ANCHO, 7))
    cx = mundo.cam_x
    pygame.draw.circle(pantalla, (255, 196, 118), (760 - int(cx * 0.02) % 160, 112), 52)
    pygame.draw.circle(pantalla, SOL, (760 - int(cx * 0.02) % 160, 112), 42)
    # Nubes bajas.
    for i in range(5):
        x = int((-100 + i * 260 - cx * 0.05) % 1600) - 100
        pygame.draw.ellipse(pantalla, (150, 82, 92), (x, 145 + (i * 17) % 45, 180, 18))
        pygame.draw.ellipse(pantalla, (188, 108, 96), (x + 40, 140 + (i * 13) % 40, 120, 14))
    # Silueta lejana.
    for i in range(16):
        x = int((-120 + i * 82 - cx * 0.12) % 1500) - 120
        h = 70 + (i * 43) % 130
        pygame.draw.rect(pantalla, LEJOS, (x, 420 - h, 74, h + 40))
        for j in range(3):
            pygame.draw.rect(pantalla, (98, 68, 74),
                             (x + 12 + j * 20, 420 - h + 16, 3, 4))
    # Edificios medios.
    for i in range(14):
        x = int((-160 + i * 112 - cx * 0.32) % 1900) - 160
        h = 96 + (i * 61) % 190
        pygame.draw.rect(pantalla, EDIFICIO, (x, 440 - h, 100, h + 100))
        pygame.draw.rect(pantalla, EDIFICIO_LUZ, (x, 440 - h, 100, 5))
        for j in range(4):
            for k in range(max(1, h // 42)):
                if (i + j + k) % 3 == 0:
                    pygame.draw.rect(pantalla, (220, 176, 98),
                                     (x + 14 + j * 20, 440 - h + 20 + k * 34, 3, 4))
    # Antenas y cables del fondo.
    for i in range(5):
        x = 90 + i * 260
        sx = int(x - cx * 0.5)
        if -80 < sx < ANCHO + 80:
            pygame.draw.line(pantalla, (46, 30, 40), (sx, 412), (sx, 230), 2)
            pygame.draw.line(pantalla, (46, 30, 40), (sx - 16, 250), (sx + 16, 250), 2)
            pygame.draw.circle(pantalla, ROJO, (sx, 230), 2)
    _cables_fondo(pantalla, mundo)


def _cables_fondo(pantalla, mundo):
    vibra = math.sin(mundo.tiempo * 2.4) * (1.5 + min(8.0, abs(mundo.viento_vx) * 0.03))
    for i in range(4):
        y0 = 190 + i * 34
        p0 = (int(-80 - mundo.cam_x * 0.2), int(y0))
        p1 = (int(ANCHO + 80 - mundo.cam_x * 0.2), int(y0 + 14))
        pasos = 24
        puntos = []
        for k in range(pasos + 1):
            t = k / pasos
            x = p0[0] + (p1[0] - p0[0]) * t
            y = p0[1] + (p1[1] - p0[1]) * t + math.sin(t * 9 + i) * vibra
            puntos.append((x, y))
        if len(puntos) > 1:
            pygame.draw.lines(pantalla, (54, 38, 44), False, puntos, 2)


def _azotea(pantalla, p, cx):
    x = p.rect.x - cx
    y = p.rect.y
    w = p.rect.width
    if not _visible_screen(x, w):
        return
    pygame.draw.rect(pantalla, SOMBRA, (x - 2, y + 8, w + 4, 16))
    pygame.draw.rect(pantalla, AZOTEA, (x, y, w, 16))
    pygame.draw.rect(pantalla, AZOTEA_LUZ, (x, y, w, 4))
    pygame.draw.rect(pantalla, (58, 44, 48), (x, y + 16, w, 10))
    for bx in range(p.rect.x + 30, p.rect.x + w, 180):
        sx = bx - cx
        pygame.draw.rect(pantalla, (58, 44, 48), (sx, y - 12, 3, 12))
        pygame.draw.rect(pantalla, METAL, (sx - 2, y - 16, 7, 5))
    for bx in range(p.rect.x + 90, p.rect.x + w, 260):
        sx = bx - cx
        pygame.draw.rect(pantalla, (70, 52, 52), (sx, y - 20, 30, 20))
        pygame.draw.rect(pantalla, (110, 78, 64), (sx + 3, y - 17, 24, 5))
        pygame.draw.circle(pantalla, (56, 40, 44), (sx + 15, y - 11), 4)


def _placa_metal(pantalla, p, cx, mundo):
    """Descanso fijo: placa metálica atornillada, visible desde la cornisa anterior."""
    x = p.rect.x - cx
    y = p.rect.y
    w = p.rect.width
    if not _visible_screen(x - 10, w + 20):
        return
    pygame.draw.rect(pantalla, (22, 24, 30), (x - 2, y + 6, w + 4, 14))
    # Soportes y remaches.
    for bx in (16, w // 2, w - 16):
        pygame.draw.rect(pantalla, (62, 68, 78), (x + bx - 3, y + 16, 6, 18))
        pygame.draw.rect(pantalla, (32, 34, 40), (x + bx - 5, y + 32, 10, 4))
    pygame.draw.rect(pantalla, (74, 82, 94), (x, y, w, 10))
    pygame.draw.rect(pantalla, (156, 170, 184), (x, y, w, 3))
    pygame.draw.rect(pantalla, (44, 50, 60), (x, y + 10, w, 6))
    for bx in (10, w - 10, w // 2):
        pygame.draw.circle(pantalla, (228, 238, 244), (x + bx, y + 5), 3)
        pygame.draw.circle(pantalla, (92, 106, 120), (x + bx, y + 5), 1)
    pygame.draw.line(pantalla, (196, 210, 220), (x + 18, y + 2), (x + w - 18, y + 2), 1)
    # Luz de descanso para verla desde la cornisa anterior.
    pulso = 0.55 + 0.45 * math.sin(mundo.tiempo * 4.0)
    color = (110, 238, 224)
    pygame.draw.circle(pantalla, (26, 56, 58), (x + 7, y - 8), 7)
    pygame.draw.circle(pantalla, color, (x + 7, y - 8), 4)
    pygame.draw.line(pantalla, color, (x + 7, y - 8), (x + 7, y - 22), 2)
    pygame.draw.rect(pantalla, (28, 30, 36), (x + w // 2 - 48, y - 28, 96, 16))
    pygame.draw.rect(pantalla, (92, 142, 142), (x + w // 2 - 46, y - 26, 92, 12), 1)
    _txt(pantalla, "DESCANSO FIJO", x + w // 2, y - 23, (164, 244, 232), 8, True,
         "centro_arriba")


def _cornisa(pantalla, c, cx, mundo):
    if getattr(c, "estado", "") == "caida":
        return
    x = c.rect.x - cx
    y = c.rect.y
    w = c.rect.width
    if not _visible_screen(x, w):
        return
    activa = getattr(c, "estado", "") == "activa"
    sacudida = 0
    if activa:
        sacudida = round(math.sin(mundo.tiempo * 55) * 2)
    x += sacudida
    pygame.draw.rect(pantalla, (28, 20, 22), (x - 2, y + 5, w + 4, 8))
    for i in range(3):
        pygame.draw.rect(pantalla, MADERA if i % 2 == 0 else MADERA_OSCURA,
                         (x + i * 2, y + i * 4, w - i * 4, 4))
    for i in range(2):
        pygame.draw.rect(pantalla, MADERA_LUZ, (x + 8 + i * 2, y + 2 + i * 4, 2, 2))
    pygame.draw.line(pantalla, MADERA_OSCURA, (x + 6, y + 2), (x + 20, y + 14), 1)
    pygame.draw.line(pantalla, MADERA_OSCURA, (x + w // 2, y + 2), (x + w // 2 + 12, y + 14), 1)
    pygame.draw.rect(pantalla, (70, 44, 34), (x + 10, y + 14, 4, 14))
    pygame.draw.rect(pantalla, (70, 44, 34), (x + w - 16, y + 14, 4, 14))
    if activa:
        pygame.draw.rect(pantalla, (40, 18, 18), (x + w // 2 - 22, y - 16, 44, 7))
        pygame.draw.rect(pantalla, (224, 146, 64),
                         (x + w // 2 - 22, y - 16, round(44 * (1.0 - c.progreso)), 7))
        _txt(pantalla, "¡CRUJE!", x + w // 2, y - 29, (255, 196, 120), 9, True, "centro_arriba")


def _tinacos(pantalla, mundo, cx):
    for refugio in mundo.refugios:
        r = refugio.rect
        x = r.x - cx
        y = r.y
        if not _visible_screen(x, r.width):
            continue
        pygame.draw.rect(pantalla, (28, 20, 22), (x + 4, y + 10, r.width + 8, r.height + 4))
        if refugio.tipo == "tinaco":
            pygame.draw.rect(pantalla, METAL, (x + 4, y + 8, 4, r.height - 8))
            pygame.draw.rect(pantalla, METAL, (x + r.width - 8, y + 8, 4, r.height - 8))
            pygame.draw.ellipse(pantalla, TINACO, (x, y, r.width, 30))
            pygame.draw.rect(pantalla, TINACO, (x, y + 14, r.width, r.height - 22))
            pygame.draw.ellipse(pantalla, TINACO_LUZ, (x + 4, y + 2, r.width - 8, 12))
            pygame.draw.ellipse(pantalla, (42, 58, 68), (x, y + r.height - 18, r.width, 18))
            pygame.draw.rect(pantalla, (208, 224, 226), (x + 8, y + 20, 3, 30))
            _txt(pantalla, "TINACO", x + r.width // 2, y - 18, CREMA, 9, True, "centro_arriba")
        else:
            pygame.draw.rect(pantalla, LADRILLO, (x, y, r.width, r.height))
            pygame.draw.rect(pantalla, LADRILLO_LUZ, (x, y, r.width, 5))
            for by in range(y + 8, y + r.height, 12):
                pygame.draw.line(pantalla, (96, 48, 44), (x, by), (x + r.width, by), 1)
            pygame.draw.rect(pantalla, (44, 28, 28), (x + r.width // 2 - 6, y - 4, 12, 6))
            _txt(pantalla, "CHIMENEA", x + r.width // 2, y - 17, CREMA, 9, True, "centro_arriba")
        # Marca de resguardo en el lado de sotavento.
        z = refugio.zona
        zx = z.x - cx
        pygame.draw.rect(pantalla, (brazo_color := (86, 174, 160)),
                         (zx, y + 24, z.width, 2), 1)
        _txt(pantalla, "REFUGIO" if refugio.direccion < 0 else "REFUGIO",
             z.centerx - cx, y + 8, (150, 222, 204), 8, True, "centro_arriba")


def _viento(pantalla, viento, cx, mundo):
    z = viento.zona
    if not _visible_screen(z.x - cx, z.width):
        return
    fase = viento.fase()
    es_contra = viento.direccion < 0
    color = ROJO if es_contra else TURQUESA
    tension = {"calma": 0.28, "aviso": 0.62, "rafaga": 1.0}[fase]
    if fase == "calma":
        color = CALMA
    elif fase == "aviso":
        color = AVISO
    # Postes y cintas a varias alturas.
    for altura in (148, 205, 262):
        pygame.draw.rect(pantalla, (44, 30, 34), (z.x - cx, altura, 4, 170))
        pygame.draw.rect(pantalla, (44, 30, 34), (z.x + z.width - cx, altura, 4, 170))
        pasos = max(1, z.width // 230)
        for i in range(pasos):
            bx = z.x + 36 + i * 230 - cx
            if bx < -120 or bx > ANCHO + 120:
                continue
            largo = 28 + 82 * tension
            caida = 34 * (1.0 - tension) + 4
            if es_contra:
                punta = (bx - largo, altura + caida)
                inicio = (bx, altura)
            else:
                punta = (bx + largo, altura + caida)
                inicio = (bx, altura)
            pygame.draw.line(pantalla, color, inicio, punta, 4 if fase == "rafaga" else 3)
            pygame.draw.polygon(pantalla, color, (
                punta,
                (punta[0] + (-8 if es_contra else 8), punta[1] - 5),
                (punta[0] + (-8 if es_contra else 8), punta[1] + 5),
            ))
            if fase == "rafaga":
                pygame.draw.line(pantalla, (255, 236, 202),
                                 (inicio[0], inicio[1] + 6), (punta[0], punta[1] + 6), 1)
    if es_contra:
        texto = {"calma": "CALMA · CINTA CAÍDA", "aviso": "AVISO ←",
                 "rafaga": "RÁFAGA ← EN CONTRA"}[fase]
    else:
        texto = {"calma": "CALMA · CINTA CAÍDA", "aviso": "AVISO →",
                 "rafaga": "RÁFAGA → A FAVOR"}[fase]
    _txt(pantalla, texto, z.centerx - cx, 124, color, 11, True, "centro_arriba")
    # Flechas sin depender del color.
    for i in range(4):
        ax = z.x + 90 + i * 250 - cx
        if 0 < ax < ANCHO:
            pygame.draw.line(pantalla, color, (ax - 8, 116), (ax + 8, 116), 2)
            pygame.draw.polygon(pantalla, color,
                                ((ax - 8 if es_contra else ax + 8, 116),
                                 (ax + (-2 if es_contra else 2), 112),
                                 (ax + (-2 if es_contra else 2), 120)))


def _dron(pantalla, dron, cx):
    if not dron.vivo and dron.aplastado <= 0:
        return
    x = dron.rect.centerx - cx
    y = dron.rect.centery
    if not _visible_screen(x - 24, 48):
        return
    if not dron.vivo:
        pygame.draw.ellipse(pantalla, (58, 48, 54), (x - 17, y - 5, 34, 12))
        return
    pygame.draw.rect(pantalla, (46, 38, 44), (x - 17, y - 8, 34, 16))
    pygame.draw.rect(pantalla, (174, 178, 182), (x - 13, y - 6, 26, 5))
    pygame.draw.circle(pantalla, (226, 94, 78), (x, y + 2), 3)
    pygame.draw.line(pantalla, (92, 88, 96), (x - 18, y - 12), (x - 6, y - 8), 2)
    pygame.draw.line(pantalla, (92, 88, 96), (x + 18, y - 12), (x + 6, y - 8), 2)
    pygame.draw.circle(pantalla, (128, 126, 134), (x - 18, y - 13), 3)
    pygame.draw.circle(pantalla, (128, 126, 134), (x + 18, y - 13), 3)
    for ox, oy, vida in dron.onda:
        if (dron.rect.centerx - ox) ** 2 + (dron.rect.centery - oy) ** 2 < 1:
            pygame.draw.circle(pantalla, (120, 218, 214), (x, y), 18, 1)
    _txt(pantalla, "DRON", x, y - 28, (236, 176, 140), 8, True, "centro_arriba")


def _caja(pantalla, caja, cx):
    c = caja.rect
    x = c.x - cx
    if not _visible_screen(x, c.width):
        return
    pygame.draw.rect(pantalla, (34, 26, 30), (x - 3, c.y - 3, c.width + 6, c.height + 6))
    pygame.draw.rect(pantalla, (176, 148, 96), (x, c.y, c.width, c.height))
    pygame.draw.rect(pantalla, (96, 74, 54), (x + 4, c.y + 4, c.width - 8, c.height - 8))
    if caja.abierta:
        pygame.draw.rect(pantalla, (20, 16, 20), (x + 10, c.y + 15, c.width - 20, 18))
        _txt(pantalla, "SIN CARGA", x + c.width // 2, c.y + 21, (184, 156, 128), 7,
             True, "centro_arriba")
    else:
        brillo = 160 + round(70 * caja.brillo)
        pygame.draw.circle(pantalla, (255, brillo, 92), (x + c.width // 2, c.y + 23), 13)
        _txt(pantalla, "?", x + c.width // 2, c.y + 11, TINTA, 22, True, "centro_arriba")


def _bateria(pantalla, b, cx):
    if b.recogida:
        return
    x = b.rect.x - cx
    if not _visible_screen(x - 18, 40):
        return
    pygame.draw.circle(pantalla, (100, 206, 218), (x + 10, b.y + 10), 18, 2)
    pygame.draw.rect(pantalla, (38, 70, 92), (x + 1, b.y + 2, 18, 17))
    pygame.draw.rect(pantalla, (96, 208, 226), (x + 4, b.y + 4, 12, 13))
    pygame.draw.rect(pantalla, (236, 252, 255), (x + 5, b.y + 5, 3, 5))
    pygame.draw.rect(pantalla, (196, 244, 248), (x + 8, b.y - 2, 5, 4))


def _engrane(pantalla, e, cx):
    if e.recogido:
        return
    x = e.rect.centerx - cx
    y = e.rect.centery
    if not _visible_screen(x - 20, 40):
        return
    pygame.draw.circle(pantalla, (255, 218, 134), (x, y), 14, 2)
    for i in range(8):
        a = math.radians(i * 45 + e.tiempo * 28)
        pygame.draw.rect(pantalla, (250, 198, 104),
                         (x + math.cos(a) * 11 - 2, y + math.sin(a) * 11 - 2, 4, 4))
    pygame.draw.circle(pantalla, (255, 238, 178), (x, y), 5)


def _banderin(pantalla, b, cx):
    x = b.x - cx
    y = b.pie_y
    if not _visible_screen(x - 24, 48):
        return
    pygame.draw.rect(pantalla, (46, 30, 32), (x - 2, y - 82, 4, 82))
    pygame.draw.rect(pantalla, (226, 188, 96), (x - 10, y - 84, 20, 5))
    color = (250, 212, 112) if b.activo else (146, 92, 76)
    pygame.draw.polygon(pantalla, color, ((x + 2, y - 76), (x + 38, y - 64), (x + 2, y - 50)))
    pygame.draw.polygon(pantalla, (58, 36, 36), ((x + 2, y - 76), (x + 38, y - 64), (x + 2, y - 50)), 1)
    if b.activo:
        pygame.draw.circle(pantalla, (255, 240, 178), (x + 2, y - 78), 3)


def _meta(pantalla, meta, cx):
    x = meta.rect.x - cx
    y = meta.rect.y
    if not _visible_screen(x - 20, meta.rect.width + 40):
        return
    pygame.draw.rect(pantalla, (36, 26, 30), (x - 10, y - 10, meta.rect.width + 20, meta.rect.height + 20))
    pygame.draw.rect(pantalla, (128, 84, 60), (x, y, meta.rect.width, meta.rect.height))
    pygame.draw.rect(pantalla, (238, 188, 96), (x + 4, y + 4, 4, meta.rect.height - 8))
    pygame.draw.rect(pantalla, (252, 236, 180), (x + meta.rect.width - 8, y + 6, 4, meta.rect.height - 12))
    for i in range(3):
        pygame.draw.rect(pantalla, (46, 32, 34), (x + 14, y + 10 + i * 24, meta.rect.width - 24, 2))
    _txt(pantalla, "SALIDA", x + meta.rect.width // 2, y - 26, (255, 218, 138), 12, True,
         "centro_arriba")


def _decoraciones(pantalla, mundo, cx):
    for signo in mundo.definicion.decoracion:
        x = signo.get("x", 0) - cx
        if x < -160 or x > ANCHO + 160:
            continue
        if signo.get("tipo") == "sign":
            texto = signo.get("texto", "")
            ancho = max(110, base.arte.fuente("chica").size(texto)[0] + 26)
            y = signo.get("y", 300)
            pygame.draw.rect(pantalla, (28, 20, 24), (x - ancho // 2, y, ancho, 24))
            pygame.draw.rect(pantalla, (102, 70, 54), (x - ancho // 2 + 3, y + 3, ancho - 6, 18))
            _txt(pantalla, texto, x, y + 6, CREMA, 10, True, "centro_arriba")
        else:
            _txt(pantalla, signo.get("texto", ""), x, signo.get("y", 330), (255, 210, 126), 18,
                 True, "centro_arriba")


def _particulas(pantalla, mundo, cx):
    for p in mundo.particulas:
        x = p.x - cx
        if x < -20 or x > ANCHO + 20:
            continue
        tam = max(1, round(p.tamano * (p.vida / max(0.01, p.vida_inicial))))
        pygame.draw.rect(pantalla, p.color, (round(x), round(p.y), tam, tam))


def _hud(pantalla, mundo):
    info = mundo.viento_info()
    _panel(pantalla, (14, 12, 392, 70), 220)
    _txt(pantalla, f"{mundo.definicion.id_nivel} · {mundo.definicion.nombre.upper()}",
         26, 19, (255, 210, 126), 13, True)
    _txt(pantalla, f"OBJETIVO {mundo.definicion.objetivo:.0f} s", 26, 38, CREMA, 11)
    _txt(pantalla, "BATERÍA" if mundo.tiene_bateria else "SIN CARGA", 26, 55,
         (122, 228, 236) if mundo.tiene_bateria else (194, 178, 156), 10, True)
    _txt(pantalla, f"ENGRANES {mundo.engranes_recogidos}/{mundo.engranes_total}",
         180, 55, (248, 208, 124), 10, True)
    if info is None:
        viento = "SIN VIENTO"
        color = (194, 184, 166)
    else:
        fase = info["fase"]
        if fase == "rafaga":
            viento = ("VIENTO ← CONTRA" if info["direccion"] < 0 else "VIENTO → A FAVOR")
        elif fase == "aviso":
            viento = ("AVISO ←" if info["direccion"] < 0 else "AVISO →")
        else:
            viento = "CALMA"
        color = {"calma": CALMA, "aviso": AVISO, "rafaga": ROJO if info["direccion"] < 0 else TURQUESA}[fase]
        if info["resguardado"]:
            viento = "REFUGIO · SIN EMPUJE"
            color = (140, 226, 198)
    _panel(pantalla, (14, 90, 392, 24), 210, color)
    _txt(pantalla, viento, 26, 95, color, 11, True)

    _panel(pantalla, (774, 12, 172, 70), 220)
    _txt(pantalla, "TIEMPO", 860, 19, CREMA, 11, False, "centro_arriba")
    _txt(pantalla, f"{mundo.tiempo:05.1f}", 860, 32, (255, 218, 138), 20, True, "centro_arriba")
    _txt(pantalla, f"/ {mundo.definicion.objetivo:.0f} s", 860, 56, (214, 200, 178), 10,
         False, "centro_arriba")

    if mundo.mensajes:
        texto = mundo.mensajes[-1]["texto"]
        ancho = max(220, base.arte.fuente("chica").size(texto)[0] + 36)
        _panel(pantalla, (ANCHO // 2 - ancho // 2, 128, ancho, 24), 215, (244, 196, 120))
        _txt(pantalla, texto, ANCHO // 2, 132, CREMA, 11, False, "centro_arriba")


def dibujar_nivel_vendaval(pantalla, mundo):
    cx = round(mundo.cam_x)
    _fondo(pantalla, mundo)

    # Plataformas estables.
    for plataforma in mundo.suelos:
        if isinstance(plataforma, CornisaFragil):
            continue
        if plataforma.tipo == "placa_metal":
            _placa_metal(pantalla, plataforma, cx, mundo)
        elif plataforma.tipo in ("azotea", "techo", "suelo"):
            _azotea(pantalla, plataforma, cx)

    # Refugios (detrás de las cornisas para que el arte las recorte).
    _tinacos(pantalla, mundo, cx)

    # Cintas de viento.
    for viento in mundo.vientos_vendaval:
        _viento(pantalla, viento, cx, mundo)

    # Corbisas frágiles, incluidas las que ya cayeron.
    for cornisa in mundo.cornisas:
        _cornisa(pantalla, cornisa, cx, mundo)

    # Cables cercanos que vibran.
    for i in range(3):
        y = 250 + i * 52
        puntos = []
        for k in range(25):
            t = k / 24
            x = -20 + t * (ANCHO + 40)
            offset = math.sin(t * 8 + mundo.tiempo * 2.8 + i) * (2 + min(9, abs(mundo.viento_vx) * 0.04))
            puntos.append((x, y + offset))
        pygame.draw.lines(pantalla, (62, 44, 50), False, puntos, 2)

    # Objetos.
    for caja in mundo.cajas:
        _caja(pantalla, caja, cx)
    for bateria in mundo.baterias:
        _bateria(pantalla, bateria, cx)
    for engrane in mundo.engranes_sueltos:
        _engrane(pantalla, engrane, cx)
    for enemigo in mundo.enemigos:
        if enemigo.tipo == "inspeccion":
            _dron(pantalla, enemigo, cx)
    for banderin in mundo.banderines:
        _banderin(pantalla, banderin, cx)
    if mundo.meta is not None:
        _meta(pantalla, mundo.meta, cx)
    _decoraciones(pantalla, mundo, cx)

    arte.dibujar_jugador(pantalla, mundo, cx)
    _particulas(pantalla, mundo, cx)
    _hud(pantalla, mundo)
