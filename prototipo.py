r"""
AZOTEAS DE LEÓN — prototipo de movimiento
=========================================

Este archivo prueba SOLO el movimiento: Neli, un piso y dos repisas.
Todavía no hay huecos, enemigos, sonido ni letrero.

Cómo ejecutarlo desde la terminal de VS Code:
    .\.venv\Scripts\python.exe prototipo.py

Controles:
    ← →  o  A D     mover. Si mantienes, acelera hasta correr.
    ESPACIO         saltar. Toque = salto bajo. Mantener = salto alto.
    R               volver al inicio.
    F1              mostrar u ocultar los datos de movimiento.
    ESC             pausa.

Los números que definen "cómo se siente" están todos en el bloque
"1. NÚMEROS PARA AJUSTAR". Cambia uno, guarda y vuelve a correr.
"""

import random

import pygame

# ---------------------------------------------------------------------------
# 1. NÚMEROS PARA AJUSTAR
# ---------------------------------------------------------------------------

ANCHO = 960
ALTO = 540
FPS = 60
TITULO = "Azoteas de León — prototipo de movimiento"

# Movimiento horizontal (píxeles por segundo)
VELOCIDAD_MAX = 280.0
ACELERACION = 800.0
ACELERACION_GIRO = 1600.0
FRENADO = 1400.0
CONTROL_AIRE = 0.40       # 40 % de la aceleración cuando estás en el aire

# Salto
IMPULSO_SALTO = -560.0
GRAVEDAD_SUBIDA = 1400.0
GRAVEDAD_BAJADA = 2000.0
CORTE_SALTO = 0.45        # al soltar ESPACIO, la subida se corta a 45 %
SALTO_MINIMO = 0.10       # segundos de subida aunque sueltes de inmediato
MARGEN_BORDE = 0.10       # "coyote time": margen para saltar tras el borde
SALTO_GUARDADO = 0.12     # "jump buffer": guarda un salto pulsado antes de caer

# Escenario
PISO_Y = 460
ANCHO_JUGADOR = 24
ALTO_JUGADOR = 40
REPISA_BAJA = pygame.Rect(700, 412, 120, 14)   # 48 px sobre el piso
REPISA_ALTA = pygame.Rect(700, 332, 120, 14)   # 128 px sobre el piso
REPISAS = (REPISA_BAJA, REPISA_ALTA)
BORDE_IZQ = 24
BORDE_DER = 936
X_INICIO = 90

# ---------------------------------------------------------------------------
# 2. PALETA (8 bits)
# ---------------------------------------------------------------------------

TINTA = (34, 25, 34)
CREMA = (242, 226, 193)
ORO = (247, 196, 86)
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
CIELO_ALTO = (36, 28, 62)
CIELO_MEDIO = (126, 56, 96)
CIELO_BAJO = (242, 142, 78)


# ---------------------------------------------------------------------------
# 3. AYUDAS PEQUEÑAS
# ---------------------------------------------------------------------------

def acercar(valor, objetivo, paso):
    """Mueve un número hacia otro sin pasarse (sirve para acelerar y frenar)."""
    if valor < objetivo:
        return min(valor + paso, objetivo)
    return max(valor - paso, objetivo)


def mezclar(color_a, color_b, t):
    """Mezcla dos colores. t=0 da color_a; t=1 da color_b."""
    return (
        round(color_a[0] + (color_b[0] - color_a[0]) * t),
        round(color_a[1] + (color_b[1] - color_a[1]) * t),
        round(color_a[2] + (color_b[2] - color_a[2]) * t),
    )


def hacer_fuente(tamano, negrita=False):
    """Fuente del sistema, sin suavizado, para que se vea de 8 bits."""
    return pygame.font.SysFont("consolas", tamano, bold=negrita)


def texto(pantalla, fuente, contenido, x, y, color, anclaje="topleft"):
    """Dibuja texto sin suavizado. Anclajes: topleft, centro, centro_arriba."""
    imagen = fuente.render(contenido, False, color)
    rect = imagen.get_rect()
    if anclaje == "centro":
        rect.center = (x, y)
    elif anclaje == "centro_arriba":
        rect.midtop = (x, y)
    else:
        rect.topleft = (x, y)
    pantalla.blit(imagen, rect)


# ---------------------------------------------------------------------------
# 4. FONDO: cielo, ciudad, techo y marcas de gis
# ---------------------------------------------------------------------------

def dibujar_cielo(superficie):
    franjas = 92
    alto_franja = ALTO // franjas + 1
    for i in range(franjas):
        t = i / (franjas - 1)
        if t < 0.55:
            color = mezclar(CIELO_ALTO, CIELO_MEDIO, t / 0.55)
        else:
            color = mezclar(CIELO_MEDIO, CIELO_BAJO, (t - 0.55) / 0.45)
        pygame.draw.rect(superficie, color, (0, i * ALTO // franjas, ANCHO, alto_franja))

    # Sol de atardecer
    pygame.draw.circle(superficie, (250, 170, 100), (168, 205), 46)
    pygame.draw.circle(superficie, (255, 212, 126), (168, 205), 36)
    pygame.draw.circle(superficie, (255, 238, 188), (168, 199), 24)


def dibujar_ciudad(superficie):
    azar = random.Random(7)
    horizonte = 470

    # Capa lejana
    lejana = (58, 40, 76)
    edificios = (
        (-10, 92, 96), (78, 54, 66), (130, 96, 120), (222, 62, 84),
        (282, 110, 142), (392, 72, 92), (462, 126, 168), (584, 58, 78),
        (642, 96, 122), (738, 70, 92), (806, 118, 146), (920, 52, 84),
    )
    for x, ancho_edif, alto_edif in edificios:
        pygame.draw.rect(superficie, lejana, (x, horizonte - alto_edif, ancho_edif, alto_edif))
        for ventana_x in range(x + 10, x + ancho_edif - 8, 16):
            for ventana_y in range(horizonte - alto_edif + 12, 452, 18):
                if azar.random() < 0.30:
                    pygame.draw.rect(superficie, (214, 156, 84), (ventana_x, ventana_y, 3, 4))

    # Torre con reloj (homenaje a las torres de la ciudad)
    pygame.draw.rect(superficie, (70, 46, 82), (430, 312, 44, 158))
    pygame.draw.rect(superficie, (78, 52, 90), (434, 300, 36, 12))
    pygame.draw.rect(superficie, (86, 58, 98), (440, 290, 24, 10))
    pygame.draw.rect(superficie, (96, 66, 108), (446, 284, 12, 6))
    pygame.draw.circle(superficie, CREMA, (452, 338), 10)
    pygame.draw.line(superficie, TINTA, (452, 338), (452, 331), 2)
    pygame.draw.line(superficie, TINTA, (452, 338), (458, 340), 2)

    # Capa cercana
    cercana = (88, 54, 80)
    medios = (
        (-10, 140, 58), (120, 92, 78), (206, 120, 50), (330, 100, 70),
        (424, 150, 86), (570, 120, 60), (680, 120, 90), (790, 160, 70),
    )
    for x, ancho_edif, alto_edif in medios:
        pygame.draw.rect(superficie, cercana, (x, horizonte - alto_edif, ancho_edif, alto_edif))
        pygame.draw.rect(superficie, (108, 68, 94), (x, horizonte - alto_edif, ancho_edif, 5))
        # Tinaco y antena en algunos techos
        if x % 3 == 0:
            pygame.draw.rect(superficie, (60, 40, 58), (x + 12, horizonte - alto_edif - 16, 16, 12))
            pygame.draw.line(superficie, (52, 36, 50), (x + 20, horizonte - alto_edif - 16), (x + 20, horizonte - alto_edif - 30), 2)
            pygame.draw.line(superficie, (52, 36, 50), (x + 14, horizonte - alto_edif - 26), (x + 26, horizonte - alto_edif - 26), 1)

    # Cables con pájaros
    puntos = ((0, 118), (120, 136), (300, 150), (480, 154), (680, 138), (820, 120), (960, 112))
    pygame.draw.lines(superficie, (44, 31, 48), False, puntos, 2)
    for x, y in ((360, 152), (560, 146), (570, 146), (700, 134)):
        pygame.draw.line(superficie, (44, 31, 48), (x - 3, y), (x, y - 3), 2)
        pygame.draw.line(superficie, (44, 31, 48), (x, y - 3), (x + 3, y), 2)

    # Un par de palomas lejanas
    pygame.draw.rect(superficie, (220, 210, 190), (620, 392, 5, 4))
    pygame.draw.rect(superficie, (200, 190, 172), (628, 394, 4, 3))


def dibujar_techo(superficie):
    # Losa del techo
    pygame.draw.rect(superficie, TERRACOTA_OSCURA, (0, PISO_Y, ANCHO, ALTO - PISO_Y))
    pygame.draw.rect(superficie, TERRACOTA, (0, PISO_Y + 4, ANCHO, ALTO - PISO_Y - 4))
    pygame.draw.rect(superficie, TERRACOTA_CLARA, (0, PISO_Y, ANCHO, 5))

    # Tejas
    for fila, y in enumerate(range(PISO_Y + 12, ALTO, 15)):
        pygame.draw.line(superficie, TERRACOTA_OSCURA, (0, y), (ANCHO, y))
        corrimiento = 0 if fila % 2 == 0 else 36
        for x in range(-72 + corrimiento, ANCHO, 72):
            pygame.draw.line(superficie, TERRACOTA_OSCURA, (x, y), (x, y + 15))

    # Pretiles a los lados (marcan el límite del piso)
    for x0 in (0, 936):
        pygame.draw.rect(superficie, TERRACOTA_OSCURA, (x0, 368, 24, 96))
        pygame.draw.rect(superficie, TERRACOTA, (x0 + 2, 372, 20, 88))
        pygame.draw.rect(superficie, TERRACOTA_CLARA, (x0, 368, 28 if x0 == 0 else 24, 7))
        for y in range(380, 456, 12):
            pygame.draw.line(superficie, TERRACOTA_OSCURA, (x0 + 2, y), (x0 + 22, y))

    # Macetas en la punta de los pretiles (fuera del área jugable)
    for x0 in (2, 940):
        pygame.draw.rect(superficie, TERRACOTA_OSCURA, (x0, 346, 18, 22))
        pygame.draw.rect(superficie, TERRACOTA, (x0 + 2, 348, 14, 18))
        pygame.draw.rect(superficie, VERDE_OSCURO, (x0 + 3, 338, 12, 10))
        pygame.draw.rect(superficie, VERDE, (x0, 332, 8, 8))
        pygame.draw.rect(superficie, VERDE, (x0 + 10, 334, 8, 7))


def dibujar_repisas(superficie):
    for repisa in REPISAS:
        x, y, ancho_rep, alto_rep = repisa
        # Cuerdas que cuelgan del techo de arriba
        for cuerda_x in (x + 20, x + ancho_rep - 22):
            pygame.draw.line(superficie, (94, 68, 52), (cuerda_x, 0), (cuerda_x, y - 2), 2)
            pygame.draw.rect(superficie, (94, 68, 52), (cuerda_x - 2, y - 6, 6, 4))
        # Tabla
        pygame.draw.rect(superficie, MADERA_OSCURA, (x - 2, y - 2, ancho_rep + 4, alto_rep + 4))
        pygame.draw.rect(superficie, MADERA, (x, y, ancho_rep, alto_rep))
        pygame.draw.rect(superficie, MADERA_CLARA, (x, y, ancho_rep, 5))
        for veta_x in range(x + 12, x + ancho_rep, 28):
            pygame.draw.line(superficie, MADERA_OSCURA, (veta_x, y + 6), (veta_x, y + alto_rep - 2))
        for clavo_x in (x + 6, x + ancho_rep - 9):
            pygame.draw.rect(superficie, TINTA, (clavo_x, y + 5, 3, 3))
        # Número de la repisa
        numero = "1" if repisa == REPISA_BAJA else "2"
        pygame.draw.rect(superficie, MADERA_CLARA, (x + 8, y + 5, 16, 8))
        texto(superficie, hacer_fuente(13, True), numero, x + 16, y + 5, TERRACOTA_OSCURA)


def dibujar_marcas(superficie, fuente_chica, fuente_media, fuente_grande):
    # Marca A: salida de la carrera
    texto(superficie, fuente_grande, "A", 140, 470, CREMA, "centro_arriba")
    texto(superficie, fuente_chica, "CORRE →", 140, 500, CREMA, "centro_arriba")
    pygame.draw.rect(superficie, CREMA, (358, PISO_Y + 2, 4, 58))
    texto(superficie, fuente_grande, "S", 370, 470, CREMA, "centro_arriba")
    texto(superficie, fuente_chica, "SALTA", 370, 500, CREMA, "centro_arriba")

    # Marca B: meta del salto largo
    pygame.draw.rect(superficie, CREMA, (518, PISO_Y + 2, 4, 58))
    texto(superficie, fuente_grande, "B", 530, 470, CREMA, "centro_arriba")
    texto(superficie, fuente_chica, "META", 530, 500, CREMA, "centro_arriba")

    # Referencias de las repisas
    texto(superficie, fuente_grande, "1", 742, 468, CREMA, "centro_arriba")
    texto(superficie, fuente_chica, "TOQUE", 742, 500, CREMA, "centro_arriba")
    texto(superficie, fuente_grande, "2", 806, 468, CREMA, "centro_arriba")
    texto(superficie, fuente_chica, "MANTÉN", 806, 500, CREMA, "centro_arriba")


def dibujar_cartel(superficie, fuente_chica, fuente_media):
    pygame.draw.rect(superficie, (52, 36, 30), (28, 18, 424, 92))
    pygame.draw.rect(superficie, (92, 60, 42), (32, 22, 416, 84))
    pygame.draw.rect(superficie, (128, 86, 58), (32, 22, 416, 4))
    texto(superficie, fuente_chica, "AZOTEAS DE LEÓN · PROTOTIPO", 44, 30, ORO)
    texto(superficie, fuente_media, "← →  MOVER      ESPACIO  SALTAR", 44, 52, CREMA)
    texto(superficie, fuente_chica, "R REINICIAR     F1 DATOS     ESC PAUSA", 44, 82, CREMA)


def crear_fondo(fuente_chica, fuente_media, fuente_grande):
    fondo = pygame.Surface((ANCHO, ALTO)).convert()
    dibujar_cielo(fondo)
    dibujar_ciudad(fondo)
    dibujar_techo(fondo)
    dibujar_repisas(fondo)
    dibujar_marcas(fondo, fuente_chica, fuente_media, fuente_grande)
    dibujar_cartel(fondo, fuente_chica, fuente_media)
    return fondo


# ---------------------------------------------------------------------------
# 5. JUGADOR
# ---------------------------------------------------------------------------

class Jugador:
    """Neli: guarda su posición, su velocidad y el estado del salto."""

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.x = float(X_INICIO)
        self.y = float(PISO_Y - ALTO_JUGADOR)
        self.rect = pygame.Rect(round(self.x), round(self.y), ANCHO_JUGADOR, ALTO_JUGADOR)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.en_piso = True
        self.margen = 0.0
        self.buffer = 0.0
        self.saltando = False
        self.tiempo_salto = 0.0
        self.corte_hecho = False
        self.facing = 1
        self.distancia = 0.0
        self.altura = 0.0
        self.base_salto = float(self.rect.bottom)
        self.midiendo = False

    def presionar_salto(self):
        """Se llama al pulsar ESPACIO; el salto se ejecuta si se puede."""
        self.buffer = SALTO_GUARDADO

    def actualizar(self, dt, direccion, salto_apretado):
        # --- temporizadores ---
        self.buffer = max(0.0, self.buffer - dt)
        self.margen = max(0.0, self.margen - dt)

        # --- movimiento horizontal ---
        if direccion != 0:
            self.facing = direccion
            objetivo = direccion * VELOCIDAD_MAX
            aceleracion = ACELERACION_GIRO if self.vel_x * direccion < 0 else ACELERACION
            if not self.en_piso:
                aceleracion *= CONTROL_AIRE
            self.vel_x = acercar(self.vel_x, objetivo, aceleracion * dt)
        elif self.en_piso:
            self.vel_x = acercar(self.vel_x, 0.0, FRENADO * dt)
        # En el aire, sin dirección, conserva la inercia.

        self.x += self.vel_x * dt
        self.x = max(BORDE_IZQ, min(self.x, BORDE_DER - ANCHO_JUGADOR))

        # --- salto ---
        if self.buffer > 0.0 and (self.en_piso or self.margen > 0.0):
            self.vel_y = IMPULSO_SALTO
            self.en_piso = False
            self.margen = 0.0
            self.buffer = 0.0
            self.saltando = True
            self.tiempo_salto = 0.0
            self.corte_hecho = False
            self.midiendo = True
            self.altura = 0.0
            self.base_salto = float(self.rect.bottom)

        # --- salto variable: si sueltas, Neli deja de subir ---
        if self.saltando:
            if self.vel_y >= 0.0:
                self.saltando = False
            else:
                self.tiempo_salto += dt
                if (not salto_apretado and self.tiempo_salto >= SALTO_MINIMO
                        and not self.corte_hecho):
                    self.vel_y *= CORTE_SALTO
                    self.corte_hecho = True

        # --- gravedad distinta al subir y al bajar ---
        gravedad = GRAVEDAD_SUBIDA if self.vel_y < 0.0 else GRAVEDAD_BAJADA
        self.vel_y = min(self.vel_y + gravedad * dt, 1400.0)

        # --- choques ---
        estaba_en_piso = self.en_piso
        self.en_piso = False
        abajo_anterior = self.y + ALTO_JUGADOR
        self.y += self.vel_y * dt
        self.rect.x = round(self.x)
        self.rect.y = round(self.y)

        if self.vel_y >= 0.0 and self.rect.bottom >= PISO_Y:
            self.y = float(PISO_Y - ALTO_JUGADOR)
            self.rect.y = round(self.y)
            self.vel_y = 0.0
            self.en_piso = True
            self.saltando = False
        else:
            for repisa in REPISAS:
                if (self.vel_y >= 0.0 and abajo_anterior <= repisa.top
                        and self.rect.bottom >= repisa.top
                        and self.rect.right > repisa.left
                        and self.rect.left < repisa.right):
                    self.y = float(repisa.top - ALTO_JUGADOR)
                    self.rect.y = round(self.y)
                    self.vel_y = 0.0
                    self.en_piso = True
                    self.saltando = False
                    break

        # --- margen de borde (coyote) y llegada al piso ---
        if estaba_en_piso and not self.en_piso and not self.saltando and self.vel_y >= 0.0:
            self.margen = MARGEN_BORDE
        if self.en_piso and self.midiendo:
            self.midiendo = False

        # --- altura máxima del último salto (para el panel F1) ---
        if self.midiendo:
            self.altura = max(self.altura, self.base_salto - (self.y + ALTO_JUGADOR))

        # --- animación de caminar ---
        if self.en_piso:
            self.distancia += abs(self.vel_x) * dt


# ---------------------------------------------------------------------------
# 6. POLVO
# ---------------------------------------------------------------------------

def crear_polvo(particulas, x, y, cantidad, fuerza):
    for _ in range(cantidad):
        particulas.append({
            "x": x + random.uniform(-8, 8),
            "y": y - random.uniform(0, 4),
            "vel_x": random.uniform(-60, 60) * fuerza,
            "vel_y": random.uniform(-90, -25),
            "vida": random.uniform(0.25, 0.45),
            "tam": random.choice((2, 2, 3)),
            "color": random.choice(((212, 176, 144), (184, 138, 108))),
        })


def actualizar_polvo(particulas, dt):
    for particula in particulas:
        particula["vida"] -= dt
        particula["x"] += particula["vel_x"] * dt
        particula["y"] += particula["vel_y"] * dt
        particula["vel_y"] += 220 * dt
    particulas[:] = [p for p in particulas if p["vida"] > 0]


def dibujar_polvo(pantalla, particulas):
    for particula in particulas:
        tamano = max(1, round(particula["tam"] * (particula["vida"] / 0.4)))
        pygame.draw.rect(
            pantalla,
            particula["color"],
            (round(particula["x"]), round(particula["y"]), tamano, tamano),
        )


# ---------------------------------------------------------------------------
# 7. DIBUJAR A NELI, SU SOMBRA Y EL PANEL
# ---------------------------------------------------------------------------

def dibujar_sombra(pantalla, jugador):
    suelo = float(PISO_Y)
    for repisa in REPISAS:
        if (jugador.rect.right > repisa.left and jugador.rect.left < repisa.right
                and jugador.rect.bottom <= repisa.top + 2):
            suelo = min(suelo, float(repisa.top))
    sombra = pygame.Surface((26, 8), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, (18, 12, 20, 80), (0, 0, 26, 8))
    pantalla.blit(sombra, (jugador.rect.centerx - 13, round(suelo) - 5))


def dibujar_jugador(pantalla, jugador):
    s = pygame.Surface((ANCHO_JUGADOR, ALTO_JUGADOR), pygame.SRCALPHA)

    def r(x, y, ancho_rect, alto_rect, color):
        pygame.draw.rect(s, color, (x, y, ancho_rect, alto_rect))

    # --- mochila con la batería ---
    r(0, 16, 8, 15, TINTA)
    r(1, 17, 6, 13, (66, 58, 84))
    r(1, 20, 6, 9, TINTA)
    r(2, 21, 4, 7, AZUL)
    r(2, 21, 2, 2, AZUL_CLARO)
    r(2, 26, 4, 1, (48, 92, 150))

    # --- piernas y zapatos ---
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

    # --- cuerpo (impermeable mostaza) ---
    r(4, 14, 16, 18, TINTA)
    r(6, 15, 12, 16, ORO)
    r(6, 15, 3, 16, (208, 154, 66))
    r(12, 16, 1, 14, (156, 108, 46))
    r(6, 28, 12, 2, (120, 82, 42))
    r(7, 19, 4, 3, (224, 174, 80))

    # --- brazo de atrás ---
    r(3, 17, 3, 10, TINTA)
    r(4, 18, 2, 8, (208, 154, 66))

    # --- cabeza ---
    r(6, 4, 13, 13, TINTA)
    r(7, 5, 11, 11, PIEL)
    r(6, 4, 13, 3, CABELLO)
    r(6, 7, 2, 6, CABELLO)
    r(14, 9, 2, 2, TINTA)
    r(15, 9, 1, 1, (255, 255, 255))
    r(17, 10, 1, 3, PIEL_OSCURA)
    r(14, 13, 2, 1, (150, 76, 62))

    # --- gorra ---
    r(5, 0, 16, 7, TINTA)
    r(6, 1, 14, 5, VERDE)
    r(7, 1, 4, 1, (110, 196, 178))
    r(4, 5, 20, 4, TINTA)
    r(5, 6, 18, 2, VERDE_OSCURO)
    r(11, 1, 2, 2, ORO)

    # --- brazo de adelante ---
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
    pantalla.blit(s, (jugador.rect.x, jugador.rect.y))


def dibujar_panel(pantalla, jugador, fuente):
    panel = pygame.Surface((238, 126), pygame.SRCALPHA)
    panel.fill((20, 16, 28, 200))
    pygame.draw.rect(panel, (238, 196, 120), (0, 0, 238, 126), 1)

    estado = "PISO" if jugador.en_piso else ("BORDE" if jugador.margen > 0 else "AIRE")
    if not jugador.en_piso and jugador.saltando and not jugador.corte_hecho:
        salto = "MANTENER"
    elif jugador.corte_hecho and not jugador.en_piso:
        salto = "TOQUE"
    elif not jugador.en_piso:
        salto = "CAYENDO"
    else:
        salto = "—"

    texto(panel, fuente, "DATOS · F1", 12, 8, ORO)
    texto(panel, fuente, f"velocidad  {abs(jugador.vel_x):3.0f} px/s", 12, 32, CREMA)
    texto(panel, fuente, f"estado     {estado}", 12, 54, CREMA)
    texto(panel, fuente, f"altura     {jugador.altura:3.0f} px", 12, 76, CREMA)
    texto(panel, fuente, f"salto      {salto}", 12, 98, CREMA)
    pantalla.blit(panel, (700, 16))


def dibujar_pausa(pantalla, fuente_titulo, fuente_media):
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((18, 12, 24, 185))
    pantalla.blit(velo, (0, 0))
    texto(pantalla, fuente_titulo, "PAUSA", ANCHO // 2, ALTO // 2 - 24, ORO, "centro")
    texto(pantalla, fuente_media, "ESC para seguir", ANCHO // 2, ALTO // 2 + 34, CREMA, "centro")


def dibujar(pantalla, fondo, jugador, particulas, fuente_chica, fuente_media,
            fuente_titulo, mostrar_panel, pausa):
    pantalla.blit(fondo, (0, 0))
    dibujar_sombra(pantalla, jugador)
    dibujar_polvo(pantalla, particulas)
    dibujar_jugador(pantalla, jugador)
    if mostrar_panel:
        dibujar_panel(pantalla, jugador, fuente_chica)
    if pausa:
        dibujar_pausa(pantalla, fuente_titulo, fuente_media)


# ---------------------------------------------------------------------------
# 8. PROGRAMA PRINCIPAL
# ---------------------------------------------------------------------------

def main():
    pygame.init()
    pygame.display.set_caption(TITULO)
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    reloj = pygame.time.Clock()

    fuente_chica = hacer_fuente(14)
    fuente_media = hacer_fuente(18, True)
    fuente_grande = hacer_fuente(30, True)
    fuente_titulo = hacer_fuente(64, True)
    fondo = crear_fondo(fuente_chica, fuente_media, fuente_grande)

    jugador = Jugador()
    particulas = []
    mostrar_panel = True
    pausa = False
    polvo_tiempo = 0.0
    corriendo = True

    while corriendo:
        dt = min(reloj.tick(FPS) / 1000.0, 1.0 / 30.0)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    pausa = not pausa
                elif evento.key == pygame.K_F1:
                    mostrar_panel = not mostrar_panel
                elif not pausa and evento.key == pygame.K_r:
                    jugador.reiniciar()
                    particulas.clear()
                    polvo_tiempo = 0.0
                elif not pausa and evento.key == pygame.K_SPACE:
                    jugador.presionar_salto()

        if not pausa:
            teclas = pygame.key.get_pressed()
            direccion = 0
            if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
                direccion -= 1
            if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                direccion += 1

            estaba_en_piso = jugador.en_piso
            jugador.actualizar(dt, direccion, teclas[pygame.K_SPACE])

            # Polvo al aterrizar
            if not estaba_en_piso and jugador.en_piso:
                crear_polvo(particulas, jugador.rect.centerx, jugador.rect.bottom, 10, 1.0)
                polvo_tiempo = 0.10

            # Polvo al correr
            if jugador.en_piso and abs(jugador.vel_x) > 170:
                polvo_tiempo -= dt
                if polvo_tiempo <= 0.0:
                    x_polvo = jugador.rect.centerx - jugador.facing * 9
                    crear_polvo(particulas, x_polvo, jugador.rect.bottom, 1, 0.6)
                    polvo_tiempo = 0.10
            else:
                polvo_tiempo = 0.0

            actualizar_polvo(particulas, dt)

        dibujar(pantalla, fondo, jugador, particulas, fuente_chica,
                fuente_media, fuente_titulo, mostrar_panel, pausa)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
