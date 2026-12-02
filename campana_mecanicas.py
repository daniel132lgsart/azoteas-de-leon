"""
Mecánicas del rediseño de 1-2: Los Andamios de la Obra
======================================================

Clases de objetos que viven en el mundo de campaña. El motor de
campana_nivel.py las actualiza y campana_arte.py las dibuja.

No modifican movimiento.py: la física de Neli sigue siendo la aprobada.
"""

import math
import random

import pygame

from config_marquesina import CABLE_1_4
from config_vendaval import CORNISA_1_3
from movimiento import Plataforma


class CajaFusibles:
    """Caja con «?» que se golpea desde abajo durante un salto."""

    def __init__(self, x, y, contenido):
        self.rect = pygame.Rect(x, y, 42, 46)
        self.contenido = contenido  # "bateria" o "engrane"
        self.abierta = False
        self.tiempo = 0.0
        self.brillo = 0.0

    def actualizar(self, dt):
        self.tiempo += dt
        self.brillo = math.sin(self.tiempo * 3.5) * 0.5 + 0.5

    def golpear(self):
        if self.abierta:
            return None
        self.abierta = True
        self.tiempo = 0.0
        return self.contenido


class BateriaSuelta:
    """Batería de Alta Carga que sale de la caja, cae y se desliza."""

    def __init__(self, x, pie_y, vel_x=0.0):
        self.rect = pygame.Rect(round(x - 10), round(pie_y - 20), 20, 20)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.vel_x = float(vel_x)
        self.vel_y = -150.0
        self.en_piso = False
        self.recogida = False
        self.tiempo = 0.0
        self.brillo = 0.0

    def actualizar(self, dt, suelos, mundo_alto):
        self.tiempo += dt
        self.brillo = math.sin(self.tiempo * 6.0) * 0.5 + 0.5
        if self.recogida:
            return
        if not self.en_piso:
            self.vel_y += 1400.0 * dt
            self.x += self.vel_x * dt
            self.y += self.vel_y * dt
            abajo_anterior = self.rect.bottom
            self.rect.x = round(self.x)
            self.rect.y = round(self.y)
            if self.vel_y >= 0:
                for plataforma in suelos:
                    p = plataforma.rect
                    if (abajo_anterior <= p.top + 1
                            and self.rect.bottom >= p.top
                            and self.rect.right > p.left
                            and self.rect.left < p.right):
                        self.y = float(p.top - self.rect.height)
                        self.rect.y = round(self.y)
                        self.vel_y = 0.0
                        self.en_piso = True
                        self.vel_x = 150.0
                        break
        else:
            self.vel_x = max(0.0, self.vel_x - 55.0 * dt)
            self.x += self.vel_x * dt
            self.rect.x = round(self.x)
            soporte = None
            for plataforma in suelos:
                p = plataforma.rect
                if (abs(self.rect.bottom - p.top) <= 1
                        and self.rect.right > p.left
                        and self.rect.left < p.right):
                    soporte = p
                    break
            if soporte is None:
                self.en_piso = False
                self.vel_y = 0.0
        if self.rect.top > mundo_alto + 100:
            self.recogida = True


class EngraneSuelto:
    """Engrane opcional del nivel. Puede flotar ligeramente."""

    def __init__(self, x, pie_y):
        self.rect = pygame.Rect(round(x - 11), round(pie_y - 22), 22, 22)
        self.recogido = False
        self.tiempo = 0.0

    def actualizar(self, dt):
        self.tiempo += dt


class DronLimpieza:
    """Dron que patrulla de lado a lado. Daña de costado y se aplasta."""

    def __init__(self, x, pie_y, radio=140, velocidad=1.3, fase=0.0):
        self.base_x = float(x)
        self.altura = 26
        self.ancho = 36
        self.rect = pygame.Rect(round(x - 18), round(pie_y - 42), 36, 26)
        self.y = float(self.rect.y)
        self.radio = radio
        self.velocidad = velocidad
        # Fase fija para que la patrulla sea reproducible entre partidas
        # y las pruebas de ruta puedan medir tiempos reales.
        self.tiempo = float(fase)
        self.vivo = True
        self.tipo = "limpieza"
        self.aplastado = 0.0

    def actualizar(self, dt):
        if not self.vivo:
            self.aplastado = max(0.0, self.aplastado - dt)
            return
        self.tiempo += dt
        self.rect.x = round(self.base_x - 18 + math.sin(self.tiempo * self.velocidad) * self.radio)
        self.rect.y = round(self.y)

    def aplastar(self):
        self.vivo = False
        self.aplastado = 0.25


class DronInspeccion:
    """Dron de inspección con una onda corta y visible."""

    def __init__(self, x, y, radio_x=70, amplitud=34, velocidad=1.5, fase=0.0):
        self.base_x = float(x)
        self.base_y = float(y)
        self.ancho = 34
        self.alto = 24
        self.rect = pygame.Rect(round(x - 17), round(y - 12), 34, 24)
        self.radio_x = radio_x
        self.amplitud = amplitud
        self.velocidad = velocidad
        self.fase = fase
        self.tiempo = fase
        self.vivo = True
        self.tipo = "inspeccion"
        self.aplastado = 0.0
        self.onda = []

    def actualizar(self, dt):
        if not self.vivo:
            self.aplastado = max(0.0, self.aplastado - dt)
            return
        self.tiempo += dt
        x = self.base_x + math.sin(self.tiempo * self.velocidad) * self.radio_x
        y = self.base_y + math.sin(self.tiempo * 2.1 + self.fase) * self.amplitud
        self.rect.topleft = (round(x - 17), round(y - 12))
        self.onda.append((self.rect.centerx, self.rect.centery, 0.45))
        for i in range(len(self.onda) - 1, -1, -1):
            ox, oy, vida = self.onda[i]
            vida -= dt
            if vida <= 0:
                self.onda.pop(i)
            else:
                self.onda[i] = (ox, oy, vida)

    def aplastar(self):
        self.vivo = False
        self.aplastado = 0.25

    def reiniciar(self):
        """Restaura el dron para reintentar desde un banderín."""
        self.vivo = True
        self.aplastado = 0.0
        self.tiempo = float(self.fase)
        self.onda.clear()
        self.rect.topleft = (round(self.base_x - 17), round(self.base_y - 12))


class CornisaFragil(Plataforma):
    """Cornisa de madera: se activa al aterrizar y cae tras 1,2 s."""

    def __init__(self, x, y, ancho, alto=14, tipo="cornisa_fragil"):
        super().__init__(x, y, ancho, alto, tipo)
        self.base_y = float(y)
        self.estado = "intacta"  # intacta, activa, cayendo, caida
        self.cuenta = 0.0
        self.cuenta_total = float(CORNISA_1_3["cuenta"])
        self.tiempo_caida = 0.0
        self.duracion_caida = float(CORNISA_1_3["caida"])
        self.aviso = 0.0

    def activar(self):
        if self.estado != "intacta":
            return False
        self.estado = "activa"
        self.cuenta = 0.0
        self.aviso = 1.0
        return True

    def actualizar(self, dt):
        self.aviso = max(0.0, self.aviso - dt)
        if self.estado == "activa":
            self.cuenta = min(self.cuenta_total, self.cuenta + dt)
            if self.cuenta >= self.cuenta_total:
                self.estado = "cayendo"
                self.tiempo_caida = 0.0
                return True
        elif self.estado == "cayendo":
            self.tiempo_caida = min(self.duracion_caida, self.tiempo_caida + dt)
            self.rect.y = round(self.base_y + 900.0 * self.tiempo_caida * self.tiempo_caida)
            if self.tiempo_caida >= self.duracion_caida:
                self.estado = "caida"
        return False

    def restaurar(self):
        self.rect.y = round(self.base_y)
        self.estado = "intacta"
        self.cuenta = 0.0
        self.tiempo_caida = 0.0
        self.aviso = 0.0

    @property
    def solida(self):
        return self.estado in ("intacta", "activa")

    @property
    def progreso(self):
        if self.cuenta_total <= 0:
            return 1.0
        return min(1.0, self.cuenta / self.cuenta_total)

    def __repr__(self):
        return f"CornisaFragil({self.rect.x}, {self.rect.y}, {self.estado})"


class RobotCompactador:
    """Robot blindado: pisotón lo retrae, un contacto nuevo lo lanza."""

    def __init__(self, x, pie_y, izquierda, derecha, velocidad=48.0):
        self.ancho = 42
        self.alto = 38
        self.rect = pygame.Rect(round(x - 21), round(pie_y - 38), 42, 38)
        self.pie_y = float(pie_y)
        self.x = float(self.rect.x)
        self.izquierda = float(izquierda)
        self.derecha = float(derecha)
        self.velocidad = velocidad
        self.direccion = 1
        self.estado = "activo"  # activo, retraido, lanzado
        self.vivo = True
        self.tipo = "robot"
        self.tiempo = 0.0
        self.tiempo_estado = 0.0
        self.contacto_liberado = False
        self.carcasa = pygame.Rect(self.rect)
        self.vel_x = 0.0
        self.rebotes = 0
        self.dano_armado = False

    def actualizar(self, dt, paredes, mundo_ancho):
        self.tiempo += dt
        self.tiempo_estado += dt
        if self.estado == "activo":
            self.x += self.direccion * self.velocidad * dt
            if self.x <= self.izquierda:
                self.x = self.izquierda
                self.direccion = 1
            elif self.x + self.ancho >= self.derecha:
                self.x = self.derecha - self.ancho
                self.direccion = -1
            self.rect.x = round(self.x)
            self.rect.y = round(self.pie_y - self.alto)
        elif self.estado == "retraido":
            self.rect.y = round(self.pie_y - 18)
            self.rect.height = 18
        elif self.estado == "lanzado":
            self.carcasa.x = round(self.carcasa.x + self.vel_x * dt)
            if self.carcasa.left <= 0 or self.carcasa.right >= mundo_ancho:
                self.vel_x *= -1
                self.rebotes += 1
            for pared in paredes:
                if self.carcasa.colliderect(pared):
                    if self.vel_x > 0:
                        self.carcasa.right = pared.left
                    else:
                        self.carcasa.left = pared.right
                    self.vel_x *= -1
                    self.rebotes += 1
                    break
            self.rect = self.carcasa
            self.dano_armado = self.tiempo_estado > 0.25
            if self.tiempo_estado > 5.0:
                self.estado = "retraido"
                self.tiempo_estado = 0.0
                self.rect = pygame.Rect(round(self.carcasa.centerx - 21),
                                        round(self.pie_y - 18), 42, 18)
                self.contacto_liberado = True

    def retraer(self):
        if self.estado != "activo":
            return False
        self.estado = "retraido"
        self.tiempo_estado = 0.0
        self.rect.height = 18
        self.rect.y = round(self.pie_y - 18)
        self.contacto_liberado = False
        return True

    def lanzar(self):
        if self.estado != "retraido" or not self.contacto_liberado:
            return False
        self.estado = "lanzado"
        self.tiempo_estado = 0.0
        self.carcasa = pygame.Rect(round(self.rect.centerx - 21),
                                   round(self.pie_y - 30), 42, 30)
        self.rect = self.carcasa
        self.vel_x = 330.0 if self.rect.centerx >= 0 else 330.0
        self.rebotes = 0
        self.dano_armado = False
        return True


class DuctoChispa:
    """Rejilla del piso que avisa y luego lanza una columna de chispas."""

    def __init__(self, x, pie_y, ancho=34, alto=140, desfase=0.0,
                 calma=2.0, aviso=0.9, chispa=1.1):
        self.rect = pygame.Rect(round(x - ancho // 2), round(pie_y - 12), ancho, 12)
        self.zona = pygame.Rect(round(x - ancho // 2), round(pie_y - alto), ancho, alto)
        self.calma = calma
        self.aviso = aviso
        self.chispa = chispa
        self.desfase = desfase
        self.tiempo = desfase
        self.chispas = []

    def actualizar(self, dt):
        self.tiempo += dt
        if self.fase() == "chispa":
            for _ in range(2):
                self.chispas.append([
                    random.uniform(self.zona.left + 5, self.zona.right - 5),
                    random.uniform(self.zona.top + 10, self.zona.bottom - 4),
                    random.uniform(0.15, 0.35),
                ])
        for i in range(len(self.chispas) - 1, -1, -1):
            chispa = self.chispas[i]
            chispa[1] -= 180 * dt
            chispa[2] -= dt
            if chispa[2] <= 0 or chispa[1] < self.zona.top:
                self.chispas.pop(i)

    def total(self):
        return self.calma + self.aviso + self.chispa

    def fase(self):
        t = self.tiempo % self.total()
        if t < self.calma:
            return "calma"
        if t < self.calma + self.aviso:
            return "aviso"
        return "chispa"

    def peligroso(self):
        return self.fase() == "chispa"


class CableCortocircuito:
    """Cable entre dos terminales con arco eléctrico cíclico."""

    def __init__(self, x, y, largo, alto=12, desfase=0.0):
        self.terminales = [
            pygame.Rect(round(x), round(y - 22), 8, 34),
            pygame.Rect(round(x + largo - 8), round(y - 22), 8, 34),
        ]
        self.zona = pygame.Rect(round(x + 8), round(y - 6), max(1, largo - 16), alto)
        self.largo = largo
        self.tiempo = float(desfase)
        self.apagado = float(CABLE_1_4["apagado"])
        self.aviso = float(CABLE_1_4["aviso"])
        self.encendido = float(CABLE_1_4["encendido"])
        self.tipo = "cable"

    @property
    def total(self):
        return self.apagado + self.aviso + self.encendido

    def actualizar(self, dt):
        self.tiempo += dt

    def fase(self):
        t = self.tiempo % self.total
        if t < self.apagado:
            return "apagado"
        if t < self.apagado + self.aviso:
            return "aviso"
        return "encendido"

    def activo(self):
        return self.fase() == "encendido"

    def progreso(self):
        t = self.tiempo % self.total
        return t / self.total

    def __repr__(self):
        return f"CableCortocircuito({self.zona.x}, {self.fase()})"


class Chispa:
    """Chispa del Guante Eléctrico de Disparo: rebota en el piso."""

    def __init__(self, x, y, direccion=1):
        self.rect = pygame.Rect(round(x - 6), round(y - 6), 12, 12)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.vel_x = 430.0 * (1 if direccion >= 0 else -1)
        self.vel_y = -250.0
        self.vida = 2.8
        self.activa = True
        self.rebotes = 0

    def actualizar(self, dt, suelos, mundo_ancho, mundo_alto=540):
        if not self.activa:
            return
        self.vida -= dt
        self.x += self.vel_x * dt
        self.y += self.vel_y * dt
        self.vel_y += 1250.0 * dt
        self.rect.x = round(self.x)
        self.rect.y = round(self.y)
        if self.vel_y > 0:
            for p in suelos:
                if p.rect.left - 6 <= self.rect.centerx <= p.rect.right + 6:
                    if self.rect.bottom >= p.rect.top and self.rect.bottom <= p.rect.top + 24:
                        self.rect.bottom = p.rect.top
                        self.y = float(self.rect.y)
                        self.vel_y = -250.0
                        self.rebotes += 1
                        break
        if (self.vida <= 0 or self.rect.right < 0 or self.rect.left > mundo_ancho
                or self.rect.top > mundo_alto + 80):
            self.activa = False

    def golpear(self):
        self.activa = False


class Extractor:
    """Extractor industrial con caja de fusibles que lo apaga 3 s."""

    def __init__(self, x, pie_y, direccion=-1, ancho_zona=260, fuerza=760.0, alto_zona=240):
        self.rect = pygame.Rect(round(x - 26), round(pie_y - 94), 52, 94)
        self.caja = pygame.Rect(round(x - 21), round(pie_y - 55), 42, 30)
        zona_x = round(x - ancho_zona) if direccion < 0 else round(x)
        self.zona = pygame.Rect(zona_x, round(pie_y - alto_zona), ancho_zona, alto_zona)
        self.direccion = -1 if direccion < 0 else 1
        self.fuerza = float(fuerza)
        self.apagado = 0.0
        self.tiempo = 0.0
        self.tipo = "extractor"

    def actualizar(self, dt):
        self.tiempo += dt
        self.apagado = max(0.0, self.apagado - dt)
        if self.apagado < 1e-6:
            self.apagado = 0.0

    def apagar(self, segundos=3.0):
        self.apagado = max(self.apagado, segundos)

    @property
    def activo(self):
        return self.apagado <= 0.0

    def fase(self):
        if self.activo:
            return "activo"
        return "apagado"


class TechoSolido:
    def __init__(self, x, y, ancho, alto, tipo="hormigon"):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.tipo = tipo
        self.rompible = False
        self.roto = False


class TabiqueRompible:
    def __init__(self, x, y, ancho=112, alto=24):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.tipo = "tabique"
        self.rompible = True
        self.roto = False
        self.tiempo = 0.0
        self.pistas = True

    def actualizar(self, dt):
        self.tiempo += dt

    def romper(self):
        if self.roto:
            return False
        self.roto = True
        return True


class ZonaSecreta:
    def __init__(self, x, y, ancho, alto):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.visitada = False
