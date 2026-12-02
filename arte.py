"""
Arte de Azoteas de León
=======================

Todo se dibuja con rectángulos, círculos y texto sin suavizado. No se
descargan imágenes: el juego pesa poco y el estilo es original.

La cámara es horizontal; el cielo cambia de atardecer a noche conforme
Neli avanza. El letrero LEÓN se dibuja con bombillas para que se pueda
encender letra por letra.
"""

import math
import random

import pygame

import nivel
from nivel import ANCHO, ALTO, MUNDO_ANCHO

# ---------------------------------------------------------------------------
# Paleta
# ---------------------------------------------------------------------------

TINTA = (30, 21, 30)
NEGRO = (12, 10, 18)
CREMA = (242, 226, 193)
ORO = (247, 196, 86)
ORO_CLARO = (255, 228, 150)
NARANJA = (240, 142, 78)
TERRACOTA = (166, 88, 62)
TERRACOTA_CLARA = (208, 124, 82)
TERRACOTA_OSCURA = (112, 58, 46)
VERDE = (58, 150, 142)
VERDE_OSCURO = (37, 98, 99)
AZUL = (86, 170, 255)
AZUL_CLARO = (190, 232, 255)
MADERA = (146, 92, 56)
MADERA_CLARA = (198, 132, 78)
MADERA_OSCURA = (84, 52, 38)
PIEL = (224, 162, 118)
PIEL_OSCURA = (188, 126, 92)
CABELLO = (74, 44, 34)
PANTALON = (56, 64, 96)
ZAPATO = (42, 33, 45)
GRIS = (120, 112, 126)
GRIS_OSCURO = (72, 64, 80)

TOLDOS = (
    (58, 150, 142),
    (214, 156, 66),
    (186, 76, 62),
    (72, 108, 158),
    (86, 132, 96),
)

FUENTES = {}


# ---------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------

def iniciar_fuentes():
    if FUENTES:
        return
    pygame.font.init()
    FUENTES["chica"] = pygame.font.SysFont("consolas", 13)
    FUENTES["normal"] = pygame.font.SysFont("consolas", 16)
    FUENTES["media"] = pygame.font.SysFont("consolas", 18, bold=True)
    FUENTES["grande"] = pygame.font.SysFont("consolas", 30, bold=True)
    FUENTES["hud"] = pygame.font.SysFont("consolas", 15, bold=True)
    FUENTES["final"] = pygame.font.SysFont("consolas", 46, bold=True)
    FUENTES["titulo"] = pygame.font.SysFont("consolas", 64, bold=True)
    FUENTES["bocadillo"] = pygame.font.SysFont("consolas", 13)


def fuente(nombre):
    if not FUENTES:
        iniciar_fuentes()
    return FUENTES[nombre]


def mezclar(color_a, color_b, t):
    t = max(0.0, min(1.0, t))
    return (
        round(color_a[0] + (color_b[0] - color_a[0]) * t),
        round(color_a[1] + (color_b[1] - color_a[1]) * t),
        round(color_a[2] + (color_b[2] - color_a[2]) * t),
    )


def texto(pantalla, fuente_usada, contenido, x, y, color, anclaje="topleft"):
    imagen = fuente_usada.render(contenido, False, color)
    rect = imagen.get_rect()
    if anclaje == "centro":
        rect.center = (x, y)
    elif anclaje == "centro_arriba":
        rect.midtop = (x, y)
    elif anclaje == "centro_abajo":
        rect.midbottom = (x, y)
    elif anclaje == "derecha":
        rect.topright = (x, y)
    else:
        rect.topleft = (x, y)
    pantalla.blit(imagen, rect)
    return rect


def panel(pantalla, rect, relleno=(20, 16, 28, 205), borde=ORO, grosor=2):
    superficie = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    superficie.fill(relleno)
    pygame.draw.rect(superficie, borde, (0, 0, rect[2], rect[3]), grosor)
    pantalla.blit(superficie, (rect[0], rect[1]))


def visible(x, ancho, cam_x):
    return x + ancho > cam_x - 80 and x < cam_x + ANCHO + 80


def dibujar_sombra(pantalla, mundo, cx, cy=0):
    jugador = mundo.jugador
    suelo = float(getattr(mundo, "mundo_alto", ALTO))
    for plataforma in mundo.suelos:
        p = plataforma.rect
        if (jugador.rect.right > p.left and jugador.rect.left < p.right
                and jugador.rect.bottom <= p.top + 2):
            suelo = min(suelo, float(p.top))
    sombra = pygame.Surface((26, 8), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, (18, 12, 20, 75), (0, 0, 26, 8))
    pantalla.blit(sombra, (jugador.rect.centerx - cx - 13,
                           round(suelo) - 5 - cy))


# ---------------------------------------------------------------------------
# Ciudad de fondo
# ---------------------------------------------------------------------------

def _crear_ciudad(ancho, capa):
    azar = random.Random(31 + capa * 17)
    edificios = []
    x = -40
    while x < ancho:
        ancho_edif = azar.randint(48, 112)
        alto_edif = azar.randint(55, 190 if capa == 0 else 165)
        tipo = azar.choices(("bloque", "torre", "domo"), (8, 1, 1))[0]
        ventanas = []
        for vx in range(10, max(12, ancho_edif - 10), 14):
            for vy in range(10, max(12, alto_edif - 10), 18):
                if azar.random() < 0.55:
                    ventanas.append((vx, vy, azar.random()))
        edificios.append({
            "x": x, "ancho": ancho_edif, "alto": alto_edif,
            "tipo": tipo, "ventanas": ventanas,
        })
        x += ancho_edif + azar.randint(2, 16)
    return edificios


CIUDAD_LEJANA = _crear_ciudad(1800, 0)
CIUDAD_MEDIA = _crear_ciudad(2800, 1)

ESTRELLAS = [
    (92, 64, 0.15), (230, 42, 0.2), (388, 82, 0.35), (520, 46, 0.4),
    (655, 92, 0.5), (742, 34, 0.4), (860, 70, 0.55), (910, 130, 0.6),
    (140, 132, 0.55), (300, 150, 0.65), (470, 120, 0.58), (610, 165, 0.7),
    (810, 150, 0.75), (50, 190, 0.8), (930, 40, 0.5), (340, 28, 0.35),
]


def _dibujar_ciudad(pantalla, capa, cam_x, factor, base_y, progreso, lejana):
    if lejana:
        color = mezclar((52, 38, 72), (22, 18, 38), progreso)
        color_luz = mezclar((70, 48, 84), (34, 26, 48), progreso)
    else:
        color = mezclar((82, 52, 78), (35, 25, 48), progreso)
        color_luz = mezclar((108, 68, 94), (52, 36, 60), progreso)

    desplazamiento = cam_x * factor
    for edificio in capa:
        x = edificio["x"] - desplazamiento
        ancho_edif = edificio["ancho"]
        alto_edif = edificio["alto"]
        if x + ancho_edif < -10 or x > ANCHO + 10:
            continue
        y = base_y - alto_edif
        pygame.draw.rect(pantalla, color, (round(x), y, ancho_edif, alto_edif))
        pygame.draw.rect(pantalla, color_luz, (round(x), y, ancho_edif, 4))

        tipo = edificio["tipo"]
        if tipo == "torre":
            pygame.draw.rect(pantalla, color, (x + 8, y - 18, 14, 18))
            pygame.draw.rect(pantalla, color, (x + ancho_edif - 22, y - 18, 14, 18))
            pygame.draw.rect(pantalla, color_luz, (x + 8, y - 18, 14, 3))
            pygame.draw.rect(pantalla, color_luz, (x + ancho_edif - 22, y - 18, 14, 3))
        elif tipo == "domo":
            pygame.draw.rect(pantalla, color, (x + ancho_edif // 2 - 14, y - 8, 28, 8))
            pygame.draw.rect(pantalla, color_luz, (x + ancho_edif // 2 - 8, y - 16, 16, 8))

        # Ventanas: cada vez más encendidas conforme cae la noche
        for vx, vy, umbral in edificio["ventanas"]:
            ventana_x = round(x + vx)
            ventana_y = y + vy
            if progreso * 1.1 + 0.14 > umbral:
                pygame.draw.rect(pantalla, (240, 188, 104), (ventana_x, ventana_y, 3, 4))
            else:
                pygame.draw.rect(pantalla, color_luz, (ventana_x, ventana_y, 3, 4))


def dibujar_cielo(pantalla, mundo):
    progreso = mundo.progreso()
    arriba = mezclar((42, 30, 70), (12, 12, 30), progreso)
    medio = mezclar((126, 56, 96), (46, 30, 68), progreso)
    abajo = mezclar((242, 142, 78), (138, 72, 88), progreso)

    franjas = 90
    alto_franja = ALTO // franjas + 1
    for i in range(franjas):
        t = i / (franjas - 1)
        if t < 0.58:
            color = mezclar(arriba, medio, t / 0.58)
        else:
            color = mezclar(medio, abajo, (t - 0.58) / 0.42)
        pygame.draw.rect(pantalla, color, (0, i * ALTO // franjas, ANCHO, alto_franja))

    # Estrellas
    for estrella_x, estrella_y, umbral in ESTRELLAS:
        if progreso > umbral:
            brillo = min(1.0, (progreso - umbral) * 4.0)
            color = mezclar(arriba, (244, 236, 214), brillo)
            pygame.draw.rect(pantalla, color, (estrella_x, estrella_y, 2, 2))
            if progreso > 0.75:
                pygame.draw.rect(pantalla, color, (estrella_x - 2, estrella_y, 1, 1))
                pygame.draw.rect(pantalla, color, (estrella_x + 3, estrella_y, 1, 1))

    # Sol que se va metiendo
    sol_y = round(205 + progreso * 190)
    if sol_y < ALTO + 40:
        pygame.draw.circle(pantalla, (250, 166, 98), (162, sol_y), 46)
        pygame.draw.circle(pantalla, (255, 212, 126), (162, sol_y), 36)
        pygame.draw.circle(pantalla, (255, 238, 188), (162, sol_y), 24)

    _dibujar_ciudad(pantalla, CIUDAD_LEJANA, mundo.cam_x, 0.18, 480, progreso, True)

    # Cables y pájaros
    cable_y = 118
    desplazamiento = mundo.cam_x * 0.06
    puntos = []
    for i in range(0, 10):
        x = -200 + i * 150 - desplazamiento % 150
        y = cable_y + 22 + 12 * math.sin(i * 0.9)
        puntos.append((x, y))
    pygame.draw.lines(pantalla, (44, 31, 48), False, puntos, 2)
    for x, y in ((430, 158), (700, 146), (980, 164)):
        pygame.draw.line(pantalla, (44, 31, 48), (x - 3, y), (x, y - 3), 2)
        pygame.draw.line(pantalla, (44, 31, 48), (x, y - 3), (x + 3, y), 2)

    _dibujar_ciudad(pantalla, CIUDAD_MEDIA, mundo.cam_x, 0.44, 505, progreso, False)

    # Neblina cálida del horizonte
    neblina = pygame.Surface((ANCHO, 40), pygame.SRCALPHA)
    neblina.fill((240, 142, 88, 20))
    pantalla.blit(neblina, (0, 455))


# ---------------------------------------------------------------------------
# Nivel: techos, pasarela, toldos, cajas
# ---------------------------------------------------------------------------

def _dibujar_fachada(pantalla, plataforma, cx, progreso):
    x, y, w, h = plataforma.rect
    if not visible(x, w, cx):
        return
    sx = round(x - cx)
    fondo = mezclar((150, 82, 58), (98, 56, 52), progreso * 0.5)
    sombra = mezclar((112, 58, 46), (72, 42, 46), progreso * 0.5)
    luz = mezclar((204, 124, 82), (146, 88, 68), progreso * 0.5)

    pygame.draw.rect(pantalla, sombra, (sx, y, w, ALTO - y))
    pygame.draw.rect(pantalla, fondo, (sx, y + 8, w, ALTO - y - 8))
    pygame.draw.rect(pantalla, luz, (sx, y, w, 7))
    pygame.draw.rect(pantalla, mezclar(luz, CREMA, 0.3), (sx, y, w, 2))

    # Ladrillos
    for fila, fy in enumerate(range(y + 16, ALTO, 18)):
        pygame.draw.line(pantalla, sombra, (sx, fy), (sx + w, fy))
        corrimiento = 0 if fila % 2 == 0 else 28
        for bx in range(-56 + corrimiento, w, 56):
            pygame.draw.line(pantalla, sombra, (sx + bx, fy), (sx + bx, fy + 18))

    # Borde roto en los extremos
    pygame.draw.rect(pantalla, TERRACOTA_OSCURA, (sx, y, 3, 60))
    pygame.draw.rect(pantalla, TERRACOTA_OSCURA, (sx + w - 3, y, 3, 60))


def _dibujar_paredes(pantalla, mundo, cx):
    # Pared del inicio
    if visible(0, 30, cx):
        x = -cx
        pygame.draw.rect(pantalla, TERRACOTA_OSCURA, (x, 320, 20, 100))
        pygame.draw.rect(pantalla, TERRACOTA, (x + 2, 324, 16, 96))
        pygame.draw.rect(pantalla, TERRACOTA_CLARA, (x - 2, 316, 24, 8))
        for y in range(334, 414, 12):
            pygame.draw.line(pantalla, TERRACOTA_OSCURA, (x + 2, y), (x + 18, y))
        pygame.draw.rect(pantalla, VERDE_OSCURO, (x + 2, 304, 16, 14))
        pygame.draw.rect(pantalla, VERDE, (x - 2, 298, 10, 10))
    # Pared del final
    if visible(4870, 40, cx):
        x = 4880 - cx
        pygame.draw.rect(pantalla, TERRACOTA_OSCURA, (x, 340, 20, 120))
        pygame.draw.rect(pantalla, TERRACOTA, (x + 2, 344, 16, 116))
        pygame.draw.rect(pantalla, TERRACOTA_CLARA, (x - 2, 334, 24, 8))
        for y in range(354, 452, 12):
            pygame.draw.line(pantalla, TERRACOTA_OSCURA, (x + 2, y), (x + 18, y))
    # Baranda izquierda de la pasarela
    if visible(2430, 40, cx):
        x = 2440 - cx
        pygame.draw.rect(pantalla, MADERA_OSCURA, (x, 430, 6, 70))
        pygame.draw.rect(pantalla, MADERA_CLARA, (x + 1, 430, 2, 70))
        pygame.draw.line(pantalla, (114, 82, 58), (x + 3, 438), (x + 18, 500), 2)
        pygame.draw.line(pantalla, (114, 82, 58), (x + 3, 460), (x + 18, 500), 2)


def _dibujar_pasarela(pantalla, plataforma, cx, progreso):
    x, y, w, h = plataforma.rect
    if not visible(x, w, cx):
        return
    sx = round(x - cx)

    # Soportes y cables
    for poste in range(x + 40, x + w, 220):
        px = round(poste - cx)
        pygame.draw.rect(pantalla, MADERA_OSCURA, (px, y + 10, 7, ALTO - y - 10))
        pygame.draw.line(pantalla, (74, 52, 42), (px + 3, y + 12), (px - 18, ALTO), 2)
        pygame.draw.line(pantalla, (74, 52, 42), (px + 3, y + 12), (px + 28, ALTO), 2)

    # Tablas
    pygame.draw.rect(pantalla, MADERA_OSCURA, (sx, y - 2, w, 20))
    pygame.draw.rect(pantalla, MADERA, (sx, y, w, 14))
    for tabla in range(x, x + w, 48):
        tx = round(tabla - cx)
        pygame.draw.line(pantalla, MADERA_OSCURA, (tx, y), (tx, y + 14), 2)
        pygame.draw.line(pantalla, MADERA_CLARA, (tx + 3, y + 3), (tx + 45, y + 3))
        pygame.draw.rect(pantalla, TINTA, (tx + 8, y + 6, 3, 3))
        pygame.draw.rect(pantalla, TINTA, (tx + 38, y + 6, 3, 3))

    # Baranda de cuerdas
    for poste in range(x + 40, x + w, 220):
        px = round(poste - cx)
        pygame.draw.rect(pantalla, MADERA_OSCURA, (px, y - 64, 6, 64))
        pygame.draw.rect(pantalla, MADERA_CLARA, (px + 1, y - 64, 2, 64))
    pygame.draw.lines(
        pantalla, (114, 82, 58), False,
        [(round(x + 40 - cx), y - 56), (round(x + 260 - cx), y - 44),
         (round(x + 480 - cx), y - 56), (round(x + 700 - cx), y - 44),
         (round(x + 920 - cx), y - 56), (round(x + 1140 - cx), y - 44),
         (round(x + 1360 - cx), y - 56), (round(x + 1580 - cx), y - 44)],
        2,
    )

    # Focos colgando
    for farol in range(x + 190, x + w, 300):
        fx = round(farol - cx)
        pygame.draw.line(pantalla, TINTA, (fx, y - 90), (fx, y - 78), 2)
        pygame.draw.circle(pantalla, (255, 214, 126), (fx, y - 72), 6)
        pygame.draw.circle(pantalla, (255, 242, 186), (fx, y - 72), 3)


def _dibujar_toldo(pantalla, plataforma, cx, indice, progreso):
    x, y, w, h = plataforma.rect
    if not visible(x, w, cx):
        return
    sx = round(x - cx)
    color = TOLDOS[indice % len(TOLDOS)]
    color_claro = mezclar(color, CREMA, 0.35)
    color_oscuro = mezclar(color, TINTA, 0.35)

    # Cuerdas que cuelgan
    for cuerda in (x + 24, x + w - 26):
        pygame.draw.line(pantalla, (88, 62, 48), (round(cuerda - cx), 0),
                         (round(cuerda - cx), y - 2), 2)
        pygame.draw.rect(pantalla, (88, 62, 48), (round(cuerda - cx) - 2, y - 7, 6, 5))

    # Estructura de la tela
    pygame.draw.rect(pantalla, color_oscuro, (sx - 2, y - 2, w + 4, 18))
    pygame.draw.rect(pantalla, color, (sx, y, w, 14))
    pygame.draw.rect(pantalla, color_claro, (sx, y, w, 4))
    pygame.draw.rect(pantalla, color_oscuro, (sx, y + 14, w, 4))

    # Franjas y remate en picos
    for franja in range(x, x + w, 44):
        fx = round(franja - cx)
        pygame.draw.rect(pantalla, color_claro, (fx + 8, y + 4, 24, 3))
    for pico in range(x, x + w, 22):
        px = round(pico - cx)
        pygame.draw.polygon(
            pantalla, color,
            ((px, y + 16), (px + 11, y + 16), (px + 11, y + 24)),
        )

    # Parche
    pygame.draw.rect(pantalla, color_oscuro, (sx + 34, y + 5, 16, 8))
    pygame.draw.rect(pantalla, color_claro, (sx + 36, y + 6, 12, 6))


def _dibujar_caja(pantalla, plataforma, cx, progreso):
    x, y, w, h = plataforma.rect
    if not visible(x, w, cx):
        return
    sx = round(x - cx)
    pygame.draw.rect(pantalla, MADERA_OSCURA, (sx, y, w, h))
    pygame.draw.rect(pantalla, MADERA, (sx + 3, y + 3, w - 6, h - 6))
    pygame.draw.rect(pantalla, MADERA_CLARA, (sx + 3, y + 3, w - 6, 4))
    for linea in range(y + 14, y + h - 4, 16):
        pygame.draw.line(pantalla, MADERA_OSCURA, (sx + 3, linea), (sx + w - 3, linea))
    pygame.draw.line(pantalla, MADERA_OSCURA, (sx, y), (sx + w, y + h), 3)
    pygame.draw.line(pantalla, MADERA_OSCURA, (sx + w, y), (sx, y + h), 3)
    etiqueta = "TALLER" if x < 2000 else "SUBIR"
    etiqueta_ancho = 34 if etiqueta == "TALLER" else 32
    pygame.draw.rect(pantalla, CREMA, (sx + w // 2 - etiqueta_ancho // 2, y + h // 2 - 4,
                                       etiqueta_ancho, 9))
    texto(pantalla, fuente("chica"), etiqueta, sx + w // 2, y + h // 2 + 1,
          TERRACOTA_OSCURA, "centro")


def _dibujar_tinaco(pantalla, plataforma, cx, progreso):
    x, y, w, h = plataforma.rect
    if not visible(x, w, cx):
        return
    sx = round(x - cx)
    pygame.draw.rect(pantalla, (58, 62, 78), (sx, y, w, h))
    pygame.draw.rect(pantalla, (122, 136, 150), (sx + 3, y + 4, w - 6, h - 4))
    pygame.draw.rect(pantalla, (178, 190, 198), (sx + 3, y, w - 6, 6))
    pygame.draw.rect(pantalla, (84, 94, 110), (sx, y + 20, w, 4))
    pygame.draw.rect(pantalla, (84, 94, 110), (sx, y + 46, w, 4))
    pygame.draw.circle(pantalla, (66, 72, 84), (sx + w - 12, y + 62), 4)


def _dibujar_letrero_estructura(pantalla, mundo, cx):
    x = nivel.X_LETRERO - 80 - cx
    if x > ANCHO or x < -300:
        return
    # Patas
    pygame.draw.rect(pantalla, (52, 44, 46), (x + 18, 330, 10, 130))
    pygame.draw.rect(pantalla, (52, 44, 46), (x + 392, 330, 10, 130))
    # Marco
    pygame.draw.rect(pantalla, (44, 36, 38), (x, 248, 420, 188))
    pygame.draw.rect(pantalla, (96, 74, 52), (x + 6, 254, 408, 176))
    pygame.draw.rect(pantalla, (34, 28, 32), (x + 12, 260, 396, 164))
    pygame.draw.rect(pantalla, ORO, (x + 12, 260, 396, 164), 2)

    # Bombillas del borde: una por engrane
    for i in range(nivel.ENGENES_TOTAL):
        bx = x + 32 + i * 64
        by = 274
        if i < mundo.focos_encendidos:
            pygame.draw.circle(pantalla, ORO_CLARO, (bx, by), 5)
            pygame.draw.circle(pantalla, (255, 246, 196), (bx, by), 2)
        else:
            pygame.draw.circle(pantalla, (72, 62, 66), (bx, by), 5)

    # Focos de las esquinas
    for bx, by in ((x + 22, 338), (x + 398, 338), (x + 22, 420), (x + 398, 420)):
        pygame.draw.circle(pantalla, (72, 62, 66), (bx, by), 3)

    dibujar_letras(pantalla, x, mundo)


FORMAS_LETRAS = {
    "L": ((0, 0, 14, 100), (0, 86, 62, 14)),
    "E": ((0, 0, 14, 100), (0, 0, 62, 14), (0, 43, 46, 14), (0, 86, 62, 14)),
    "O": ((0, 0, 62, 14), (0, 86, 62, 14), (0, 0, 14, 100), (48, 0, 14, 100)),
    "N": (
        (0, 0, 14, 100), (48, 0, 14, 100),
        (14, 0, 10, 16), (20, 16, 10, 16), (26, 32, 10, 16),
        (32, 48, 10, 16), (38, 64, 8, 16), (44, 80, 8, 16),
    ),
}


def _dibujar_letra(pantalla, forma, x, y, encendida):
    for bx, by, bw, bh in FORMAS_LETRAS[forma]:
        rect = (x + bx, y + by, bw, bh)
        if encendida:
            pygame.draw.rect(pantalla, (138, 82, 38), rect)
            pygame.draw.rect(pantalla, ORO, (rect[0] + 2, rect[1] + 2, rect[2] - 4, rect[3] - 4))
            color_bulbo = ORO_CLARO
        else:
            pygame.draw.rect(pantalla, (48, 40, 44), rect)
            pygame.draw.rect(pantalla, (40, 34, 40), (rect[0] + 2, rect[1] + 2, rect[2] - 4, rect[3] - 4))
            color_bulbo = (70, 60, 64)

        # Bombillas a lo largo del segmento
        if bw > bh:
            for paso in range(rect[0] + 8, rect[0] + bw - 4, 12):
                pygame.draw.circle(pantalla, color_bulbo, (paso, rect[1] + bh // 2), 2)
        else:
            for paso in range(rect[1] + 8, rect[1] + bh - 4, 12):
                pygame.draw.circle(pantalla, color_bulbo, (rect[0] + bw // 2, paso), 2)


def dibujar_letras(pantalla, x, mundo):
    y = 300
    letras = ("L", "E", "O", "N")
    for i, letra in enumerate(letras):
        encendida = i < mundo.letras_encendidas
        pos_x = x + 52 + i * 88
        if letra == "O":
            pygame.draw.rect(pantalla, (60, 46, 40), (pos_x - 8, y - 18, 12, 12))
            pygame.draw.rect(pantalla, (60, 46, 40), (pos_x + 14, y - 12, 22, 10))
            if encendida:
                pygame.draw.rect(pantalla, ORO, (pos_x - 6, y - 16, 8, 8))
                pygame.draw.rect(pantalla, ORO, (pos_x + 16, y - 10, 18, 6))
        _dibujar_letra(pantalla, letra, pos_x, y, encendida)


def _dibujar_socket(pantalla, mundo, cx):
    if not visible(4200, 90, cx):
        return
    x = 4210 - cx
    pygame.draw.rect(pantalla, (54, 46, 50), (x, 424, 62, 36))
    pygame.draw.rect(pantalla, (112, 100, 92), (x + 4, 428, 54, 28))
    pygame.draw.rect(pantalla, (30, 28, 34), (x + 14, 432, 34, 12))
    pygame.draw.rect(pantalla, ORO, (x + 8, 420, 46, 6))
    pygame.draw.line(pantalla, (70, 62, 52), (x + 50, 426), (x + 160, 398), 2)
    if not mundo.bateria_entregada:
        pygame.draw.rect(pantalla, AZUL, (x + 18, 434, 26, 8))
        pygame.draw.rect(pantalla, AZUL_CLARO, (x + 20, 435, 8, 4))
        pygame.draw.circle(pantalla, (255, 238, 188), (x + 31, 438), 3)
    texto(pantalla, fuente("chica"), "BATERÍA", x + 31, 464, CREMA, "centro_arriba")


# ---------------------------------------------------------------------------
# Objetos
# ---------------------------------------------------------------------------

def _dibujar_engrane(pantalla, engrane, cx, tiempo):
    if engrane.recogido or not visible(engrane.x - 20, 40, cx):
        return
    sx = round(engrane.x - cx)
    sy = round(engrane.y)
    angulo = engrane.angulo + tiempo * 30
    # Halo
    halo = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.circle(halo, (247, 196, 86, 28), (24, 24), 23)
    pantalla.blit(halo, (sx - 24, sy - 24))
    # Dientes
    for i in range(8):
        a = math.radians(angulo + i * 45)
        tx = sx + math.cos(a) * 15
        ty = sy + math.sin(a) * 15
        pygame.draw.rect(pantalla, ORO, (round(tx) - 3, round(ty) - 3, 7, 7))
    pygame.draw.circle(pantalla, (214, 150, 46), (sx, sy), 13)
    pygame.draw.circle(pantalla, ORO, (sx, sy), 11)
    pygame.draw.circle(pantalla, (255, 230, 150), (sx, sy), 8)
    pygame.draw.circle(pantalla, (146, 92, 30), (sx, sy), 4)
    # Brillo
    pygame.draw.rect(pantalla, CREMA, (sx - 4, sy - 8, 3, 3))


def _dibujar_banderin(pantalla, banderin, cx):
    if not visible(banderin.x - 30, 40, cx):
        return
    x = banderin.x - cx
    y = banderin.pie_y
    pygame.draw.rect(pantalla, (54, 42, 42), (x - 3, y - 86, 5, 86))
    pygame.draw.rect(pantalla, ORO, (x - 6, y - 90, 11, 6))
    color = ORO if banderin.activo else (120, 84, 80)
    onda = math.sin(banderin.tiempo * 5.0) * 4
    pygame.draw.polygon(
        pantalla, color,
        ((x + 2, y - 82), (x + 42, y - 76 + onda), (x + 2, y - 56)),
    )
    pygame.draw.line(pantalla, (180, 128, 68), (x + 2, y - 82), (x + 42, y - 76 + onda), 1)


def _dibujar_paloma(pantalla, paloma, cx):
    if not visible(paloma.x - 10, 20, cx):
        return
    x = round(paloma.x - cx)
    y = round(paloma.y)
    if paloma.posada:
        pygame.draw.rect(pantalla, (194, 188, 178), (x, y - 6, 8, 6))
        pygame.draw.rect(pantalla, (130, 126, 126), (x - 3, y - 3, 4, 3))
        pygame.draw.rect(pantalla, (236, 232, 222), (x + 1, y - 8, 4, 4))
        pygame.draw.rect(pantalla, (214, 150, 60), (x + 5, y - 8, 2, 1))
    else:
        ala = int(paloma.tiempo * 18) % 2
        pygame.draw.rect(pantalla, (224, 220, 210), (x, y - 5, 9, 5))
        if ala:
            pygame.draw.line(pantalla, (236, 232, 222), (x + 2, y - 6), (x - 2, y - 13), 3)
        else:
            pygame.draw.line(pantalla, (236, 232, 222), (x + 3, y - 4), (x + 8, y - 12), 3)


def _dibujar_gato(pantalla, mundo, cx):
    gato = mundo.gato
    if not visible(gato.x - 30, 60, cx):
        return
    x = round(gato.x - cx)
    y = round(gato.pie_y)
    if gato.despierto:
        pygame.draw.ellipse(pantalla, (196, 120, 66), (x - 20, y - 15, 38, 14))
        pygame.draw.rect(pantalla, (196, 120, 66), (x + 8, y - 25, 14, 14))
        pygame.draw.polygon(pantalla, (196, 120, 66), ((x + 9, y - 25), (x + 12, y - 32), (x + 15, y - 25)))
        pygame.draw.polygon(pantalla, (196, 120, 66), ((x + 16, y - 25), (x + 19, y - 32), (x + 22, y - 25)))
        pygame.draw.rect(pantalla, TINTA, (x + 12, y - 22, 2, 2))
        pygame.draw.rect(pantalla, TINTA, (x + 18, y - 22, 2, 2))
        pygame.draw.line(pantalla, (196, 120, 66), (x - 20, y - 10), (x - 32, y - 22), 3)
        if gato.tiempo > 0:
            panel(pantalla, (x + 24, y - 58, 54, 22), (242, 226, 193, 235), TINTA, 1)
            texto(pantalla, fuente("bocadillo"), "¡Miau!", x + 51, y - 54, TINTA, "centro_arriba")
    else:
        pygame.draw.ellipse(pantalla, (196, 120, 66), (x - 22, y - 13, 42, 13))
        pygame.draw.rect(pantalla, (196, 120, 66), (x + 8, y - 22, 15, 12))
        pygame.draw.polygon(pantalla, (196, 120, 66), ((x + 9, y - 22), (x + 12, y - 29), (x + 15, y - 22)))
        pygame.draw.polygon(pantalla, (196, 120, 66), ((x + 16, y - 22), (x + 19, y - 29), (x + 22, y - 22)))
        pygame.draw.line(pantalla, TINTA, (x + 12, y - 18), (x + 15, y - 18), 1)
        pygame.draw.line(pantalla, TINTA, (x + 18, y - 18), (x + 21, y - 18), 1)
        pygame.draw.line(pantalla, (196, 120, 66), (x - 24, y - 5), (x - 34, y - 2), 3)


def _dibujar_don_chuy(pantalla, mundo, cx):
    if not visible(2760, 140, cx):
        return
    x = 2800 - cx
    y = 500
    # Banquito
    pygame.draw.rect(pantalla, (76, 52, 38), (x - 2, y - 16, 50, 8))
    pygame.draw.rect(pantalla, (58, 38, 30), (x + 2, y - 8, 5, 8))
    pygame.draw.rect(pantalla, (58, 38, 30), (x + 40, y - 8, 5, 8))
    # Cuerpo sentado
    pygame.draw.rect(pantalla, (56, 78, 98), (x + 8, y - 46, 28, 30))
    pygame.draw.rect(pantalla, (88, 52, 40), (x + 8, y - 18, 29, 6))
    pygame.draw.rect(pantalla, (56, 78, 98), (x, y - 42, 9, 20))
    pygame.draw.rect(pantalla, PIEL, (x - 2, y - 24, 8, 7))
    # Cabeza
    pygame.draw.rect(pantalla, TINTA, (x + 8, y - 62, 24, 19))
    pygame.draw.rect(pantalla, PIEL, (x + 10, y - 60, 20, 16))
    pygame.draw.rect(pantalla, (94, 64, 42), (x + 9, y - 63, 22, 3))
    pygame.draw.rect(pantalla, TINTA, (x + 20, y - 54, 2, 2))
    pygame.draw.rect(pantalla, (238, 230, 210), (x + 6, y - 68, 32, 6))
    pygame.draw.rect(pantalla, (202, 176, 126), (x + 10, y - 70, 24, 4))
    pygame.draw.rect(pantalla, ORO, (x + 6, y - 68, 32, 2))
    # Termo y radio
    pygame.draw.rect(pantalla, (62, 72, 62), (x + 36, y - 20, 8, 18))
    pygame.draw.rect(pantalla, (192, 196, 186), (x + 37, y - 22, 6, 4))
    pygame.draw.rect(pantalla, (54, 48, 46), (x + 46, y - 15, 20, 13))
    pygame.draw.rect(pantalla, (96, 84, 68), (x + 48, y - 13, 16, 8))
    pygame.draw.circle(pantalla, ORO, (x + 56, y - 9), 2)
    pygame.draw.line(pantalla, TINTA, (x + 62, y - 15), (x + 68, y - 28), 2)
    # Bocadillo si Neli está cerca
    if abs(mundo.jugador.rect.centerx - 2800) < 170 and mundo.estado == "jugando":
        bx = x - 30
        by = y - 116
        panel(pantalla, (bx, by, 138, 48), (242, 226, 193, 238), TINTA, 2)
        pygame.draw.polygon(pantalla, (242, 226, 193), ((bx + 50, by + 48), (bx + 58, by + 58), (bx + 64, by + 48)))
        texto(pantalla, fuente("bocadillo"), "Arriba: engranes.", bx + 69, by + 8, TINTA, "centro_arriba")
        texto(pantalla, fuente("bocadillo"), "Abajo: sombra.", bx + 69, by + 25, TINTA, "centro_arriba")


def _dibujar_chalk(pantalla, mundo, cx):
    color = (242, 226, 193)
    ox = -cx
    # Taller
    texto(pantalla, fuente("grande"), "SALTA", ox + 340, 424, color, "centro_arriba")
    texto(pantalla, fuente("chica"), "1 TOQUE", ox + 465, 426, color, "centro_arriba")
    texto(pantalla, fuente("chica"), "2 MANTÉN", ox + 572, 426, color, "centro_arriba")
    # Letrero del taller (arriba, sin tapar el sol)
    panel(pantalla, (ox + 420, 120, 300, 72), (84, 56, 40, 230), (162, 112, 70), 3)
    texto(pantalla, fuente("media"), "TALLER DE NELI", ox + 570, 130, ORO, "centro_arriba")
    texto(pantalla, fuente("chica"), "← → MOVER   ESPACIO SALTAR", ox + 570, 154, CREMA, "centro_arriba")
    texto(pantalla, fuente("chica"), "R: BANDERÍN   ESC: PAUSA", ox + 570, 170, CREMA, "centro_arriba")

    # Hueco 1
    if visible(820, 160, cx):
        panel(pantalla, (ox + 820, 340, 92, 40), (84, 56, 40, 230), (162, 112, 70), 2)
        texto(pantalla, fuente("media"), "¡SALTA!", ox + 866, 346, ORO, "centro_arriba")

    # Banderín y hueco 2
    texto(pantalla, fuente("chica"), "BANDERÍN", ox + 1700, 384, CREMA, "centro_arriba")
    if visible(1780, 160, cx):
        panel(pantalla, (ox + 1795, 340, 92, 40), (84, 56, 40, 230), (162, 112, 70), 2)
        texto(pantalla, fuente("media"), "¡SALTA!", ox + 1841, 346, ORO, "centro_arriba")

    # Bifurcación
    if visible(2160, 300, cx):
        pygame.draw.rect(pantalla, (84, 56, 40), (ox + 2168, 340, 8, 80))
        panel(pantalla, (ox + 2160, 250, 230, 98), (84, 56, 40, 235), (162, 112, 70), 3)
        texto(pantalla, fuente("media"), "ELIGE TU CAMINO", ox + 2275, 258, ORO, "centro_arriba")
        texto(pantalla, fuente("chica"), "↑ TOLDOS · 6 ENGRANES", ox + 2275, 284, CREMA, "centro_arriba")
        texto(pantalla, fuente("chica"), "↓ PASARELA · SEGURA", ox + 2275, 302, CREMA, "centro_arriba")
        pygame.draw.line(pantalla, (162, 112, 70), (ox + 2160, 268), (ox + 2130, 268), 3)


def _dibujar_decoracion(pantalla, mundo, cx):
    # Ropa tendida en la pasarela
    if visible(3540, 260, cx):
        ox = 3540 - cx
        pygame.draw.line(pantalla, (96, 72, 52), (ox, 438), (ox + 220, 430), 2)
        for i, color in enumerate(((196, 84, 72), (226, 196, 104), (98, 134, 166))):
            px = ox + 20 + i * 62
            pygame.draw.rect(pantalla, color, (px, 434, 26, 34))
            pygame.draw.rect(pantalla, mezclar(color, CREMA, 0.3), (px, 434, 26, 4))
            pygame.draw.line(pantalla, (96, 72, 52), (px + 5, 432), (px + 5, 434), 2)
            pygame.draw.line(pantalla, (96, 72, 52), (px + 20, 432), (px + 20, 434), 2)

    # Sillas y proyector en la terraza
    if visible(4050, 380, cx):
        ox = 4050 - cx
        for i in range(3):
            sx = ox + 16 + i * 46
            pygame.draw.rect(pantalla, (64, 88, 96), (sx, 430, 24, 6))
            pygame.draw.rect(pantalla, (64, 88, 96), (sx + 2, 414, 20, 18))
            pygame.draw.rect(pantalla, (44, 64, 72), (sx + 3, 436, 3, 24))
            pygame.draw.rect(pantalla, (44, 64, 72), (sx + 18, 436, 3, 24))
        # Proyector
        pygame.draw.rect(pantalla, (54, 44, 42), (ox + 280, 424, 36, 24))
        pygame.draw.circle(pantalla, (196, 204, 196), (ox + 314, 436), 7)
        pygame.draw.circle(pantalla, (120, 170, 190), (ox + 314, 436), 3)
        pygame.draw.line(pantalla, (54, 44, 42), (ox + 298, 448), (ox + 298, 460), 2)

    # Banderines de la terraza
    if visible(4060, 800, cx):
        ox = 4060 - cx
        pygame.draw.line(pantalla, (80, 58, 48), (ox + 10, 390), (ox + 330, 372), 2)
        for i in range(9):
            bx = ox + 28 + i * 34
            by = 390 - i * 2
            color = (196, 84, 72) if i % 2 == 0 else (226, 196, 104)
            pygame.draw.polygon(pantalla, color, ((bx, by), (bx + 22, by - 4), (bx + 11, by + 10)))

    # Maceta final
    if visible(4820, 80, cx):
        ox = 4820 - cx
        pygame.draw.rect(pantalla, TERRACOTA_OSCURA, (ox, 430, 28, 30))
        pygame.draw.rect(pantalla, TERRACOTA, (ox + 3, 432, 22, 26))
        pygame.draw.rect(pantalla, VERDE_OSCURO, (ox + 4, 416, 20, 16))
        pygame.draw.rect(pantalla, VERDE, (ox, 410, 12, 12))


def _dibujar_particulas(pantalla, mundo, cx):
    for particula in mundo.particulas:
        if not visible(round(particula.x), 4, cx):
            continue
        tamano = max(1, round(particula.tamano * (particula.vida / max(0.01, particula.vida_inicial))))
        pygame.draw.rect(
            pantalla, particula.color,
            (round(particula.x - cx), round(particula.y), tamano, tamano),
        )
    for hoja in mundo.hojas:
        if not visible(round(hoja.x), 8, cx):
            continue
        pygame.draw.line(
            pantalla, hoja.color,
            (round(hoja.x - cx), round(hoja.y)),
            (round(hoja.x - cx) + 5, round(hoja.y) + 2), 2,
        )


# ---------------------------------------------------------------------------
# Neli
# ---------------------------------------------------------------------------

def dibujar_jugador(pantalla, mundo, cx, cy=0):
    jugador = mundo.jugador
    dibujar_sombra(pantalla, mundo, cx, cy)
    s = pygame.Surface((24, 40), pygame.SRCALPHA)

    def r(x, y, ancho_rect, alto_rect, color):
        pygame.draw.rect(s, color, (x, y, ancho_rect, alto_rect))

    # Mochila con batería
    r(0, 16, 8, 15, TINTA)
    r(1, 17, 6, 13, (66, 58, 84))
    r(1, 20, 6, 9, TINTA)
    if not mundo.bateria_entregada:
        r(2, 21, 4, 7, AZUL)
        r(2, 21, 2, 2, AZUL_CLARO)
        r(2, 26, 4, 1, (48, 92, 150))
    else:
        r(2, 22, 4, 5, (46, 42, 58))

    # Piernas
    if not jugador.en_piso:
        pierna_izq, pie_izq = (6, 31), (5, 36)
        pierna_der, pie_der = (13, 30), (13, 35)
    elif abs(jugador.vel_x) > 20:
        cuadro = int(jugador.distancia // 9) % 4
        if cuadro == 0:
            pierna_izq, pie_izq = (6, 29), (5, 36)
            pierna_der, pie_der = (13, 29), (13, 36)
        elif cuadro == 1:
            pierna_izq, pie_izq = (8, 30), (7, 36)
            pierna_der, pie_der = (12, 28), (12, 35)
        elif cuadro == 2:
            pierna_izq, pie_izq = (8, 30), (7, 36)
            pierna_der, pie_der = (13, 29), (14, 36)
        else:
            pierna_izq, pie_izq = (5, 28), (4, 35)
            pierna_der, pie_der = (14, 30), (14, 36)
    else:
        pierna_izq, pie_izq = (6, 29), (5, 36)
        pierna_der, pie_der = (13, 29), (13, 36)

    for (px, py), (qx, qy) in ((pierna_izq, pie_izq), (pierna_der, pie_der)):
        r(px - 1, py - 1, 6, 10, TINTA)
        r(px, py, 4, 8, PANTALON)
        r(qx, qy, 7, 4, TINTA)
        r(qx + 1, qy, 6, 3, ZAPATO)

    # Cuerpo
    r(4, 14, 16, 18, TINTA)
    r(6, 15, 12, 16, ORO)
    r(6, 15, 3, 16, (208, 154, 66))
    r(12, 16, 1, 14, (156, 108, 46))
    r(6, 28, 12, 2, (120, 82, 42))
    r(7, 19, 4, 3, (224, 174, 80))

    # Brazo de atrás
    r(3, 17, 3, 10, TINTA)
    r(4, 18, 2, 8, (208, 154, 66))

    # Cabeza
    r(6, 4, 13, 13, TINTA)
    r(7, 5, 11, 11, PIEL)
    r(6, 4, 13, 3, CABELLO)
    r(6, 7, 2, 6, CABELLO)
    r(14, 9, 2, 2, TINTA)
    r(15, 9, 1, 1, (255, 255, 255))
    r(17, 10, 1, 3, PIEL_OSCURA)
    r(14, 13, 2, 1, (150, 76, 62))

    # Gorra
    r(5, 0, 16, 7, TINTA)
    r(6, 1, 14, 5, VERDE)
    r(7, 1, 4, 1, (110, 196, 178))
    r(4, 5, 20, 4, TINTA)
    r(5, 6, 18, 2, VERDE_OSCURO)
    r(11, 1, 2, 2, ORO)

    # Brazo de adelante
    if not jugador.en_piso:
        r(17, 13, 5, 11, TINTA)
        r(18, 14, 3, 9, ORO)
        r(18, 12, 3, 3, PIEL)
    else:
        balanceo = 1 if (jugador.en_piso and abs(jugador.vel_x) > 20
                         and int(jugador.distancia // 9) % 2 == 1) else 0
        r(17, 16 + balanceo, 5, 12, TINTA)
        r(18, 17 + balanceo, 3, 9, ORO)
        r(18, 25 + balanceo, 3, 3, PIEL)

    if jugador.facing < 0:
        s = pygame.transform.flip(s, True, False)
    pantalla.blit(s, (jugador.rect.x - cx, jugador.rect.y - cy))


# ---------------------------------------------------------------------------
# HUD y pantallas
# ---------------------------------------------------------------------------

def _icono_bateria(pantalla, x, y, entregada):
    pygame.draw.rect(pantalla, TINTA, (x, y, 12, 19))
    pygame.draw.rect(pantalla, CREMA if not entregada else GRIS, (x + 1, y + 1, 10, 17), 1)
    pygame.draw.rect(pantalla, (60, 54, 52), (x + 4, y - 2, 4, 3))
    if not entregada:
        pygame.draw.rect(pantalla, AZUL, (x + 3, y + 4, 6, 11))
        pygame.draw.rect(pantalla, AZUL_CLARO, (x + 4, y + 5, 2, 4))
    else:
        pygame.draw.line(pantalla, GRIS, (x + 3, y + 9), (x + 9, y + 9), 2)


def _icono_engrane(pantalla, x, y, radio=7):
    for i in range(8):
        a = math.radians(i * 45)
        pygame.draw.rect(pantalla, ORO, (x + math.cos(a) * radio - 2, y + math.sin(a) * radio - 2, 4, 4))
    pygame.draw.circle(pantalla, ORO, (x, y), 5)
    pygame.draw.circle(pantalla, (146, 92, 30), (x, y), 2)


def dibujar_hud(pantalla, mundo):
    panel(pantalla, (16, 14, 310, 58), (18, 14, 24, 205), (238, 196, 120), 2)
    _icono_bateria(pantalla, 32, 33, mundo.bateria_entregada)
    texto(pantalla, fuente("chica"), "BATERÍA", 54, 26, CREMA)
    etiqueta = "ENTREGADA" if mundo.bateria_entregada else "EN LA MOCHILA"
    texto(pantalla, fuente("chica"), etiqueta, 54, 42, ORO if not mundo.bateria_entregada else CREMA)
    _icono_engrane(pantalla, 176, 42)
    texto(pantalla, fuente("media"), f"{mundo.engranes_recogidos}/{nivel.ENGENES_TOTAL}", 190, 33, CREMA)
    texto(pantalla, fuente("chica"), "ENGRANES", 190, 50, CREMA)

    panel(pantalla, (802, 14, 142, 58), (18, 14, 24, 205), (238, 196, 120), 2)
    texto(pantalla, fuente("chica"), "TIEMPO", 872, 21, CREMA, "centro_arriba")
    tiempo = mundo.tiempo if mundo.estado == "jugando" else mundo.tiempo_final
    texto(pantalla, fuente("media"), nivel.formatear_tiempo(tiempo), 872, 36, ORO, "centro_arriba")

    if mundo.mensajes:
        mensaje = mundo.mensajes[-1]["texto"]
        ancho = max(160, fuente("chica").size(mensaje)[0] + 36)
        panel(pantalla, (ANCHO // 2 - ancho // 2, 86, ancho, 24), (18, 14, 24, 210), (238, 196, 120), 1)
        texto(pantalla, fuente("chica"), mensaje, ANCHO // 2, 89, CREMA, "centro_arriba")


def dibujar_pausa(pantalla):
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((14, 10, 20, 190))
    pantalla.blit(velo, (0, 0))
    panel(pantalla, (230, 118, 500, 304), (20, 16, 28, 240), (238, 196, 120), 3)
    texto(pantalla, fuente("titulo"), "PAUSA", ANCHO // 2, 142, ORO, "centro_arriba")
    lineas = (
        "← →  o  A D     MOVER",
        "ESPACIO           SALTAR",
        "  toque = bajo · mantener = alto",
        "R                 VOLVER AL BANDERÍN",
        "ESC               SEGUIR JUGANDO",
    )
    for i, linea in enumerate(lineas):
        texto(pantalla, fuente("normal"), linea, ANCHO // 2, 222 + i * 28, CREMA, "centro_arriba")
    texto(pantalla, fuente("chica"), "La batería debe llegar al letrero LEÓN",
          ANCHO // 2, 388, ORO, "centro_arriba")


def dibujar_final(pantalla, mundo):
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((12, 10, 18, 155))
    pantalla.blit(velo, (0, 0))
    panel(pantalla, (214, 132, 532, 314), (20, 16, 28, 242), (247, 196, 86), 3)
    texto(pantalla, fuente("final"), "¡ENTREGADO!", ANCHO // 2, 146, ORO, "centro_arriba")
    texto(pantalla, fuente("normal"), "EL LETRERO LEÓN ESTÁ ENCENDIDO",
          ANCHO // 2, 206, CREMA, "centro_arriba")

    texto(pantalla, fuente("normal"), "TIEMPO", 320, 252, CREMA, "derecha")
    texto(pantalla, fuente("final"), nivel.formatear_tiempo(mundo.tiempo_final),
          350, 238, ORO, "topleft")
    texto(pantalla, fuente("normal"), "ENGRANES", 320, 306, CREMA, "derecha")
    _icono_engrane(pantalla, 368, 316, 8)
    texto(pantalla, fuente("grande"), f"{mundo.engranes_recogidos} / {nivel.ENGENES_TOTAL}",
          390, 296, ORO, "topleft")
    texto(pantalla, fuente("normal"), "RUTA", 320, 356, CREMA, "derecha")
    texto(pantalla, fuente("media"), mundo.etiqueta_ruta(), 350, 352, CREMA, "topleft")

    pygame.draw.line(pantalla, (90, 70, 54), (292, 382), (668, 382), 2)
    texto(pantalla, fuente("normal"), "R: jugar otra vez", ANCHO // 2, 392, ORO, "centro_arriba")
    texto(pantalla, fuente("chica"), "Esc: salir", ANCHO // 2, 418, CREMA, "centro_arriba")


# ---------------------------------------------------------------------------
# Dibujo completo
# ---------------------------------------------------------------------------

def dibujar(pantalla, mundo, pausa=False, mostrar_final=True, mostrar_pausa=True):
    cx = round(mundo.cam_x)
    dibujar_cielo(pantalla, mundo)

    # Arquitectura
    for plataforma in mundo.suelos:
        if plataforma.tipo == "techo" or plataforma.tipo == "terraza":
            _dibujar_fachada(pantalla, plataforma, cx, mundo.progreso())
    for plataforma in mundo.suelos:
        if plataforma.tipo == "pasarela":
            _dibujar_pasarela(pantalla, plataforma, cx, mundo.progreso())
    _dibujar_paredes(pantalla, mundo, cx)
    _dibujar_letrero_estructura(pantalla, mundo, cx)

    # Superficies
    for plataforma in mundo.suelos:
        tipo = plataforma.tipo
        if tipo in ("techo", "terraza"):
            continue
        if tipo == "pasarela":
            continue
        if tipo == "toldo":
            indice = 0
            for i, p in enumerate(mundo.suelos):
                if p is plataforma:
                    indice = max(0, i - 9)
                    break
            _dibujar_toldo(pantalla, plataforma, cx, indice, mundo.progreso())
        elif tipo == "caja":
            _dibujar_caja(pantalla, plataforma, cx, mundo.progreso())
        elif tipo == "tinaco":
            _dibujar_tinaco(pantalla, plataforma, cx, mundo.progreso())
        elif tipo == "toldo_rescate":
            x, y, w, h = plataforma.rect
            if visible(x, w, cx):
                sx = round(x - cx)
                pygame.draw.rect(pantalla, (112, 58, 46), (sx - 2, y - 2, w + 4, 16))
                pygame.draw.rect(pantalla, (186, 76, 62), (sx, y, w, 12))
                pygame.draw.rect(pantalla, CREMA, (sx, y, w, 3))
                for pico in range(x, x + w, 18):
                    px = round(pico - cx)
                    pygame.draw.polygon(pantalla, (186, 76, 62),
                                        ((px, y + 12), (px + 9, y + 12), (px + 9, y + 20)))
                for resorte in range(x + 10, x + w - 10, 24):
                    rx = round(resorte - cx)
                    pygame.draw.line(pantalla, CREMA, (rx, y + 14), (rx + 4, y + 22), 2)
                    pygame.draw.line(pantalla, CREMA, (rx + 4, y + 22), (rx + 8, y + 14), 2)
        elif tipo == "gato":
            continue

    # Detalles del mundo
    _dibujar_chalk(pantalla, mundo, cx)
    _dibujar_decoracion(pantalla, mundo, cx)
    _dibujar_socket(pantalla, mundo, cx)

    # Objetos
    _dibujar_banderin(pantalla, mundo.banderin, cx)
    for engrane in mundo.engranes:
        _dibujar_engrane(pantalla, engrane, cx, mundo.tiempo)
    for paloma in mundo.palomas:
        _dibujar_paloma(pantalla, paloma, cx)
    _dibujar_gato(pantalla, mundo, cx)
    _dibujar_don_chuy(pantalla, mundo, cx)

    # Neli y partículas
    dibujar_jugador(pantalla, mundo, cx)
    _dibujar_particulas(pantalla, mundo, cx)

    # HUD y pantallas
    if not pausa and mundo.estado != "fin":
        dibujar_hud(pantalla, mundo)
    elif pausa:
        dibujar_hud(pantalla, mundo)
    if pausa and mostrar_pausa:
        dibujar_pausa(pantalla)
    elif mundo.estado == "fin" and mostrar_final:
        dibujar_final(pantalla, mundo)

    if mundo.fade > 0:
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((8, 6, 12, int(255 * min(1.0, mundo.fade))))
        pantalla.blit(velo, (0, 0))
