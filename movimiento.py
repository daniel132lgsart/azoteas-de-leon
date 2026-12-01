"""
Movimiento de Neli (versión del juego completo)
==============================================

Es el mismo movimiento del prototipo que ya aprobaste. Solo se agregaron
dos cosas que el nivel necesita:
  - plataformas de cualquier tamaño (antes eran dos repisas fijas),
  - paredes laterales que no se pueden atravesar.

Los números de salto, carrera y frenado NO cambiaron.

El prototipo original queda intacto en prototipo.py.
"""

import pygame

# ---------------------------------------------------------------------------
# Números del movimiento (idénticos al prototipo aprobado)
# ---------------------------------------------------------------------------

ANCHO_JUGADOR = 24
ALTO_JUGADOR = 40

VELOCIDAD_MAX = 280.0
ACELERACION = 800.0
ACELERACION_GIRO = 1600.0
FRENADO = 1400.0
CONTROL_AIRE = 0.40

IMPULSO_SALTO = -560.0
GRAVEDAD_SUBIDA = 1400.0
GRAVEDAD_BAJADA = 2000.0
CORTE_SALTO = 0.45
SALTO_MINIMO = 0.10
MARGEN_BORDE = 0.10
SALTO_GUARDADO = 0.12

# El toldo de rescate del primer hueco rebota
IMPULSO_RESORTE = -640.0


class Plataforma:
    """Una superficie sobre la que Neli puede pararse (siempre desde arriba)."""

    def __init__(self, x, y, ancho, alto, tipo="normal", resorte=False):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.tipo = tipo
        self.resorte = resorte

    def __repr__(self):
        return f"Plataforma({self.rect.x}, {self.rect.y}, tipo={self.tipo})"


def acercar(valor, objetivo, paso):
    if valor < objetivo:
        return min(valor + paso, objetivo)
    return max(valor - paso, objetivo)


class Jugador:
    """Neli: posición, velocidad y estado del salto."""

    def __init__(self, x=100, pie_y=420):
        self.ancho = ANCHO_JUGADOR
        self.alto = ALTO_JUGADOR
        self.eventos = []
        self.reiniciar(x, pie_y)

    def reiniciar(self, x, pie_y):
        self.x = float(x)
        self.y = float(pie_y - ALTO_JUGADOR)
        self.rect = pygame.Rect(round(self.x), round(self.y), self.ancho, self.alto)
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
        self.eventos.clear()

    def colocar(self, x, pie_y):
        """Mueve a Neli sin tocar la cámara ni el tiempo (para reaparecer)."""
        self.x = float(x)
        self.y = float(pie_y - ALTO_JUGADOR)
        self.rect.topleft = (round(self.x), round(self.y))
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.en_piso = True
        self.margen = 0.0
        self.buffer = 0.0
        self.saltando = False
        self.tiempo_salto = 0.0
        self.corte_hecho = False
        self.midiendo = False
        self.altura = 0.0
        self.base_salto = float(self.rect.bottom)

    def presionar_salto(self):
        self.buffer = SALTO_GUARDADO

    def actualizar(self, dt, direccion, salto_apretado, suelos, paredes=(),
                   limite_izq=0.0, limite_der=960.0):
        self.eventos.clear()
        self.buffer = max(0.0, self.buffer - dt)
        self.margen = max(0.0, self.margen - dt)

        # ---- horizontal ----
        if direccion != 0:
            self.facing = direccion
            objetivo = direccion * VELOCIDAD_MAX
            aceleracion = ACELERACION_GIRO if self.vel_x * direccion < 0 else ACELERACION
            if not self.en_piso:
                aceleracion *= CONTROL_AIRE
            self.vel_x = acercar(self.vel_x, objetivo, aceleracion * dt)
        elif self.en_piso:
            self.vel_x = acercar(self.vel_x, 0.0, FRENADO * dt)

        self.x += self.vel_x * dt
        self.rect.x = round(self.x)

        # ---- paredes laterales ----
        for pared in paredes:
            if self.rect.colliderect(pared):
                if self.vel_x > 0:
                    self.x = float(pared.left - self.ancho)
                elif self.vel_x < 0:
                    self.x = float(pared.right)
                else:
                    if self.rect.centerx < pared.centerx:
                        self.x = float(pared.left - self.ancho)
                    else:
                        self.x = float(pared.right)
                self.rect.x = round(self.x)
                self.vel_x = 0.0

        self.x = max(limite_izq, min(self.x, limite_der - self.ancho))
        self.rect.x = round(self.x)

        # ---- salto ----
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
            self.eventos.append("salto")

        # ---- salto variable ----
        if self.saltando:
            if self.vel_y >= 0.0:
                self.saltando = False
            else:
                self.tiempo_salto += dt
                if (not salto_apretado and self.tiempo_salto >= SALTO_MINIMO
                        and not self.corte_hecho):
                    self.vel_y *= CORTE_SALTO
                    self.corte_hecho = True

        # ---- gravedad ----
        gravedad = GRAVEDAD_SUBIDA if self.vel_y < 0.0 else GRAVEDAD_BAJADA
        self.vel_y = min(self.vel_y + gravedad * dt, 1400.0)

        # ---- vertical y plataformas ----
        estaba_en_piso = self.en_piso
        self.en_piso = False
        abajo_anterior = self.y + self.alto
        self.y += self.vel_y * dt
        self.rect.y = round(self.y)

        aterrizo = False
        reboto = False

        if self.vel_y >= 0.0:
            for plataforma in suelos:
                p = plataforma.rect
                if (abajo_anterior <= p.top + 1
                        and self.rect.bottom >= p.top
                        and self.rect.right > p.left
                        and self.rect.left < p.right):
                    self.y = float(p.top - self.alto)
                    self.rect.y = round(self.y)
                    if plataforma.resorte:
                        self.vel_y = IMPULSO_RESORTE
                        self.en_piso = False
                        self.saltando = False
                        self.midiendo = False
                        self.eventos.append("resorte")
                        reboto = True
                    else:
                        self.vel_y = 0.0
                        self.en_piso = True
                        self.saltando = False
                        aterrizo = True
                    break

        # ---- margen de borde, aterrizaje y altura ----
        if estaba_en_piso and not self.en_piso and not self.saltando and self.vel_y >= 0.0:
            self.margen = MARGEN_BORDE
        if aterrizo:
            if not estaba_en_piso:
                self.eventos.append("aterrizaje")
            self.midiendo = False
        if reboto and not estaba_en_piso:
            self.eventos.append("aterrizaje")

        if self.midiendo:
            self.altura = max(self.altura, self.base_salto - (self.y + self.alto))

        if self.en_piso:
            self.distancia += abs(self.vel_x) * dt

    def caja(self):
        return self.rect
