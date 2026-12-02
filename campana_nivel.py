"""
Motor de los niveles 1-2 a 1-5
==============================

Física de Neli aprobada en movimiento.py, más las mecánicas del rediseño
de 1-2: cámara vertical opcional, cajas de fusibles, batería, drones,
robots compactadores con carcasa, ductos de chispas y tabiques rompibles.

No dibuja ni suena: eso lo hacen campana_arte.py y el audio del juego.
"""

import math
import random

import pygame

from movimiento import Jugador, Plataforma, VELOCIDAD_MAX
from campana_mecanicas import (
    BateriaSuelta, CableCortocircuito, CajaFusibles, CornisaFragil, DronInspeccion,
    Chispa, DronLimpieza, DuctoChispa, EngraneSuelto, Extractor, RobotCompactador,
    TabiqueRompible, TechoSolido, ZonaSecreta,
)
from config_vendaval import VIENTO_1_3

ANCHO = 960
ALTO = 540


def limitar(valor, minimo, maximo):
    return max(minimo, min(valor, maximo))


def formatear_tiempo(segundos):
    minutos = int(segundos // 60)
    resto = segundos - minutos * 60
    return f"{minutos}:{resto:04.1f}"


class PlataformaMovil(Plataforma):
    def __init__(self, x, y, ancho, alto, eje, amplitud, velocidad, fase=0.0, tipo="toldo_movil"):
        super().__init__(x, y, ancho, alto, tipo)
        self.base_x = float(x)
        self.base_y = float(y)
        self.eje = eje
        self.amplitud = amplitud
        self.velocidad = velocidad
        self.fase = fase
        self.tiempo = 0.0
        self.dx = 0
        self.dy = 0

    def actualizar(self, dt):
        self.tiempo += dt
        desplazamiento = math.sin(self.tiempo * self.velocidad + self.fase) * self.amplitud
        nuevo_x = self.base_x + (desplazamiento if self.eje == "x" else 0.0)
        nuevo_y = self.base_y + (desplazamiento if self.eje == "y" else 0.0)
        self.dx = round(nuevo_x) - self.rect.x
        self.dy = round(nuevo_y) - self.rect.y
        self.rect.x = round(nuevo_x)
        self.rect.y = round(nuevo_y)


class SistemaViento:
    def __init__(self, zona, calma=2.2, aviso=1.2, rafaga=1.6, desfase=0.0, fuerza=-300.0):
        self.zona = pygame.Rect(zona)
        self.calma = calma
        self.aviso = aviso
        self.rafaga = rafaga
        self.desfase = desfase
        self.fuerza = fuerza
        self.tiempo = 0.0

    def actualizar(self, dt):
        self.tiempo += dt

    def total(self):
        return self.calma + self.aviso + self.rafaga

    def fase(self):
        t = (self.tiempo + self.desfase) % self.total()
        if t < self.calma:
            return "calma"
        if t < self.calma + self.aviso:
            return "aviso"
        return "rafaga"

    def esta_en_rafaga(self):
        return self.fase() == "rafaga"


class VientoVendaval:
    """Viento bidireccional de 1-3.

    Dirección -1: ráfaga roja hacia la izquierda (en contra).
    Dirección +1: ráfaga turquesa hacia la derecha (a favor).
    """

    def __init__(self, zona, direccion=-1, desfase=0.0, config=None):
        self.zona = pygame.Rect(zona)
        self.direccion = -1 if direccion < 0 else 1
        cfg = dict(VIENTO_1_3)
        if config:
            cfg.update(config)
        self.calma = float(cfg["calma"])
        self.aviso = float(cfg["aviso"])
        self.rafaga = float(cfg["rafaga"])
        self.fuerza_suelo = float(cfg["fuerza_suelo"])
        self.fuerza_aire = float(cfg["fuerza_aire"])
        self.extra_suelo = float(cfg["extra_suelo"])
        self.extra_aire = float(cfg["extra_aire"])
        self.frenado = float(cfg["frenado"])
        self.desfase = float(desfase)
        self.tiempo = 0.0

    def actualizar(self, dt):
        self.tiempo += dt

    def total(self):
        return self.calma + self.aviso + self.rafaga

    def fase(self):
        t = (self.tiempo + self.desfase) % self.total()
        if t < self.calma:
            return "calma"
        if t < self.calma + self.aviso:
            return "aviso"
        return "rafaga"

    def en_rafaga(self):
        return self.fase() == "rafaga"

    def en_aviso(self):
        return self.fase() == "aviso"

    def texto_direccion(self):
        return "IZQUIERDA" if self.direccion < 0 else "DERECHA"

    def __repr__(self):
        return f"VientoVendaval({self.zona.x}, dir={self.direccion}, fase={self.fase()})"


class RefugioViento:
    """Tinaco o chimenea sólida con una zona de resguardo a sotavento."""

    def __init__(self, x, pie_y, ancho=70, alto=90, tipo="tinaco",
                 direccion=-1, ancho_zona=150, margen_cabeza=7, solido=True):
        self.rect = pygame.Rect(round(x), round(pie_y - alto), ancho, alto)
        self.pie_y = float(pie_y)
        self.tipo = tipo
        self.direccion = -1 if direccion < 0 else 1
        if self.direccion < 0:
            zona_x = self.rect.left - ancho_zona
        else:
            zona_x = self.rect.right
        zona_top = self.rect.top + margen_cabeza
        self.zona = pygame.Rect(round(zona_x), round(zona_top),
                                ancho_zona, max(1, round(pie_y - zona_top)))
        self.ancho_zona = ancho_zona
        self.margen_cabeza = margen_cabeza
        self.solido = solido

    def __repr__(self):
        return f"RefugioViento({self.tipo}, {self.rect.x}, dir={self.direccion})"


class Banderin:
    def __init__(self, x, pie_y, respawn_x=None, respawn_pie_y=None):
        self.x = float(x)
        self.pie_y = float(pie_y)
        self.respawn_x = float(respawn_x if respawn_x is not None else x + 20)
        self.respawn_pie_y = float(respawn_pie_y if respawn_pie_y is not None else pie_y)
        self.activo = False
        self.tiempo = 0.0

    def actualizar(self, dt):
        self.tiempo += dt


class Meta:
    def __init__(self, x, y, ancho, alto, tipo="salida"):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.tipo = tipo


class GuanteObjeto:
    def __init__(self, x, pie_y):
        self.x = float(x)
        self.pie_y = float(pie_y)
        self.recogido = False

    def rect(self):
        return pygame.Rect(round(self.x - 12), round(self.pie_y - 24), 24, 24)


class Motor:
    def __init__(self, x, pie_y, pared):
        self.x = float(x)
        self.pie_y = float(pie_y)
        self.pared = pygame.Rect(pared)
        self.activo = False
        self.rect = pygame.Rect(round(x - 22), round(pie_y - 42), 44, 42)


class Ventilador:
    def __init__(self, x, pie_y, zona, pared, duracion=3.5):
        self.x = float(x)
        self.pie_y = float(pie_y)
        self.zona = pygame.Rect(zona)
        self.pared = pygame.Rect(pared)
        self.activo = True
        self.apagado = 0.0
        self.duracion = duracion
        self.rect = pygame.Rect(round(x - 24), round(pie_y - 48), 48, 48)


class Particula:
    def __init__(self, x, y, vel_x, vel_y, vida, color, tamano=3, gravedad=220):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.vida = vida
        self.vida_inicial = vida
        self.color = color
        self.tamano = tamano
        self.gravedad = gravedad


class DefinicionNivel:
    def __init__(self, id_nivel, nombre, objetivo, tema, mundo_ancho, spawn,
                 suelos, paredes, moviles, vientos, banderines, meta,
                 guante=None, motor=None, ventilador=None, decoracion=None,
                 mundo_alto=ALTO, camara_vertical=False, cajas=None,
                 enemigos=None, ductos=None, techos=None, engranes=None,
                 zona_secreta=None, engranes_total=0, mensaje_inicial=None,
                 vientos_vendaval=None, refugios=None, restaurar_cornisas=False, cables=None, extractores=None):
        self.id_nivel = id_nivel
        self.nombre = nombre
        self.objetivo = objetivo
        self.tema = tema
        self.mundo_ancho = mundo_ancho
        self.mundo_alto = mundo_alto
        self.spawn = spawn
        self.suelos = suelos
        self.paredes = paredes
        self.moviles = moviles
        self.vientos = vientos
        self.banderines = banderines
        self.meta = meta
        self.guante = guante
        self.motor = motor
        self.ventilador = ventilador
        self.decoracion = decoracion or []
        self.camara_vertical = camara_vertical
        self.cajas = cajas or []
        self.enemigos = enemigos or []
        self.ductos = ductos or []
        self.techos = techos or []
        self.engranes = engranes or []
        self.zona_secreta = zona_secreta
        self.engranes_total = int(engranes_total)
        self.mensaje_inicial = mensaje_inicial
        self.vientos_vendaval = vientos_vendaval or []
        self.refugios = refugios or []
        self.restaurar_cornisas = bool(restaurar_cornisas)
        self.cables = cables or []
        self.extractores = extractores or []


class MundoCampana:
    def __init__(self, definicion):
        self.definicion = definicion
        self.world_ancho = definicion.mundo_ancho
        self.mundo_alto = int(definicion.mundo_alto)
        if definicion.camara_vertical:
            # En la torre de 1-2 el elevador debe ganar a la losa estática
            # que queda debajo cuando ambos están a la misma altura.
            self.suelos = list(definicion.moviles) + list(definicion.suelos)
        else:
            self.suelos = list(definicion.suelos) + list(definicion.moviles)
        self.moviles = list(definicion.moviles)
        self.paredes = list(definicion.paredes)
        self.vientos = list(definicion.vientos)
        self.vientos_vendaval = list(definicion.vientos_vendaval)
        self.refugios = list(definicion.refugios)
        for refugio in self.refugios:
            if refugio.solido and refugio.rect not in self.paredes:
                self.paredes.append(refugio.rect)
        self.cornisas = [p for p in self.suelos if isinstance(p, CornisaFragil)]
        self.cables = list(definicion.cables)
        self.extractores = list(definicion.extractores)
        self.chispas = []
        self._mirando = 1
        self.viento_vx = 0.0
        self.viento_actual = None
        self.banderines = list(definicion.banderines)
        self.meta = definicion.meta
        self.motor = definicion.motor
        self.ventilador = definicion.ventilador
        self.guante_objeto = definicion.guante

        self.cajas = list(definicion.cajas)
        self.enemigos = list(definicion.enemigos)
        self.ductos = list(definicion.ductos)
        self.techos = list(definicion.techos)
        self.tabiques = [t for t in self.techos if isinstance(t, TabiqueRompible)]
        self.engranes_sueltos = list(definicion.engranes)
        self.baterias = []
        self.zona_secreta = definicion.zona_secreta
        self.engranes_total = definicion.engranes_total or len(self.engranes_sueltos)
        self.engranes_recogidos = 0
        self.ruta_secreta = False
        self.tiene_bateria = False
        self.bateria_entregada = True
        self.invulnerable = 0.0
        self._franja_bateria = 0.0

        self.jugador = Jugador(*definicion.spawn)
        self.tiene_guante = False
        self.pulso_cooldown = 0.0
        self._pulso_pedido = False
        self.pulsos = []

        self.tiempo = 0.0
        self.tiempo_final = 0.0
        self.estado = "jugando"
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.cam_snap = True
        self.cam_y_snap = True
        self.fade = 0.0
        self.particulas = []
        self.mensajes = []
        self._eventos = []
        self._tiempo_paso = 0.0
        self._tiempo_viento_aviso = 0.0
        self._punto_reaparicion = definicion.spawn
        self._top_antes = self.jugador.rect.top
        self._abajo_antes = self.jugador.rect.bottom

        self._colocar_camara_inicial()
        self._avisar(f"{definicion.nombre} · {self._texto_objetivo()}", 3.0)
        if self.vientos_vendaval:
            self._avisar("Cintas rojas: viento en contra · turquesas: a favor", 3.4)
        if definicion.mensaje_inicial:
            self._avisar(definicion.mensaje_inicial, 4.0)
        if definicion.guante is not None:
            self._avisar("Recoge el guante y usa E para el pulso", 3.5)

    def _texto_objetivo(self):
        if self.definicion.objetivo is None:
            return "LLEGA A LA SALIDA"
        return f"OBJETIVO {self.definicion.objetivo:.0f} s"

    def _avisar(self, texto, duracion=2.0):
        self.mensajes.append({"texto": texto, "tiempo": duracion})

    def eventos(self):
        return list(self._eventos)

    # ----- entrada --------------------------------------------------------

    def presionar_salto(self):
        if self.estado == "jugando":
            self.jugador.presionar_salto()

    def presionar_pulso(self):
        if self.estado == "jugando":
            self._pulso_pedido = True

    def reaparecer(self):
        if self.estado != "jugando":
            return
        x, pie = self._punto_reaparicion
        self.jugador.colocar(x, pie)
        self.viento_vx = 0.0
        self.viento_actual = None
        self.chispas = []
        if self.definicion.restaurar_cornisas:
            for cornisa in self.cornisas:
                cornisa.restaurar()
                if cornisa not in self.suelos:
                    self.suelos.append(cornisa)
            for enemigo in self.enemigos:
                if enemigo.tipo == "inspeccion":
                    enemigo.reiniciar()
        self.cam_snap = True
        self.cam_y_snap = True
        self.fade = 1.0
        self.invulnerable = max(self.invulnerable, 0.45)
        self._colocar_camara_inmediata()
        self._eventos.append("reaparecer")

    def recibir_dano(self, causa="golpe"):
        if self.estado != "jugando" or self.invulnerable > 0.0:
            return False
        if self.tiene_bateria:
            self.tiene_bateria = False
            self.bateria_entregada = True
            self.invulnerable = 1.5
            self._eventos.append("golpe_bateria")
            self._avisar("La batería resistió el golpe; ahora vuelve a ser normal", 2.2)
            self._polvo(8, 1.1)
            return True
        self._eventos.append("golpe")
        self.reaparecer()
        return True

    # ----- actualización --------------------------------------------------

    def actualizar(self, dt, direccion, salto_apretado):
        self._eventos = []
        self._actualizar_mensajes(dt)
        if self.fade > 0:
            self.fade = max(0.0, self.fade - dt * 2.4)
        if self.invulnerable > 0:
            self.invulnerable = max(0.0, self.invulnerable - dt)

        if self.estado != "jugando":
            self._actualizar_particulas(dt)
            self._actualizar_camara(dt)
            return

        self.tiempo += dt
        self.pulso_cooldown = max(0.0, self.pulso_cooldown - dt)

        for caja in self.cajas:
            caja.actualizar(dt)
        for ducto in self.ductos:
            ducto.actualizar(dt)
        for tabique in self.tabiques:
            tabique.actualizar(dt)
        for viento in self.vientos_vendaval:
            viento.actualizar(dt)
        for cable in self.cables:
            cable.actualizar(dt)
        for extractor in self.extractores:
            extractor.actualizar(dt)
        for chispa in self.chispas:
            chispa.actualizar(dt, self.suelos, self.world_ancho, self.mundo_alto)
        self.chispas = [c for c in self.chispas if c.activa]
        self._actualizar_cornisas(dt)
        self._actualizar_enemigos(dt)
        for bateria in self.baterias:
            bateria.actualizar(dt, self.suelos, self.mundo_alto)

        self._top_antes = self.jugador.rect.top
        self._abajo_antes = self.jugador.rect.bottom
        soporte = self._soporte_movil()
        for plataforma in self.moviles:
            plataforma.actualizar(dt)
        if soporte is not None and self.jugador.en_piso:
            self.jugador.x += soporte.dx
            self.jugador.y += soporte.dy
            self.jugador.x = limitar(self.jugador.x, 0.0,
                                     self.world_ancho - self.jugador.ancho)
            self.jugador.rect.topleft = (round(self.jugador.x), round(self.jugador.y))

        for viento in self.vientos:
            viento.actualizar(dt)

        self._actualizar_ventilador(dt)

        viento_activo = self._viento_sobre_jugador()
        if direccion:
            self._mirando = 1 if direccion > 0 else -1
        self.jugador.actualizar(
            dt, direccion, salto_apretado, self.suelos, self.paredes,
            0.0, float(self.world_ancho),
        )
        if viento_activo and not self.jugador.en_piso:
            self.jugador.vel_x = max(-VELOCIDAD_MAX - 80,
                                     self.jugador.vel_x + self._fuerza_viento(dt))
        self._aplicar_viento_vendaval(dt)
        self._aplicar_extractores(dt)
        self._revisar_cornisas()
        self._revisar_cables()
        self._revisar_chispas()

        self._eventos.extend(self.jugador.eventos)
        self._efectos_jugador()
        self._actualizar_pasos(dt)

        self._colision_techos()
        self._colisiones_enemigos()
        self._revisar_ductos()
        self._revisar_cajas()
        self._revisar_baterias()
        self._recoger_engranes()
        self._recoger_guante()
        self._revisar_banderines()
        self._revisar_zona_secreta()
        self._revisar_pulso()
        self._revisar_meta()

        if self.jugador.rect.top > self.mundo_alto + 90:
            self.reaparecer()
        else:
            self._actualizar_camara(dt)

        self._actualizar_particulas(dt)

    def _soporte_movil(self):
        if not self.jugador.en_piso:
            return None
        for plataforma in self.moviles:
            p = plataforma.rect
            if (abs(p.top - self.jugador.rect.bottom) <= 1
                    and self.jugador.rect.right > p.left
                    and self.jugador.rect.left < p.right):
                return plataforma
        return None

    def _viento_sobre_jugador(self):
        for viento in self.vientos:
            if (viento.esta_en_rafaga() and not self.jugador.en_piso
                    and viento.zona.colliderect(self.jugador.rect)):
                return True
        return False

    def _fuerza_viento(self, dt):
        for viento in self.vientos:
            if (viento.esta_en_rafaga()
                    and viento.zona.colliderect(self.jugador.rect)):
                return viento.fuerza * dt
        return 0.0

    # ----- viento bidireccional y cornisas de 1-3 -----------------------

    def _actualizar_cornisas(self, dt):
        for cornisa in self.cornisas:
            se_cayo = cornisa.actualizar(dt)
            if se_cayo or (not cornisa.solida and cornisa in self.suelos):
                if cornisa in self.suelos:
                    self.suelos.remove(cornisa)
                if se_cayo:
                    self._eventos.append("cornisa_caida")
                    self._avisar("¡La cornisa cedió!", 1.2)
                    self._polvo(10, 1.2)

    def _revisar_cables(self):
        for cable in self.cables:
            if cable.activo() and cable.zona.colliderect(self.jugador.rect):
                self.recibir_dano("cable")
                return

    def _revisar_cornisas(self):
        if not self.jugador.en_piso:
            return
        for cornisa in self.cornisas:
            if cornisa.estado != "intacta":
                continue
            if (abs(self.jugador.rect.bottom - cornisa.rect.top) <= 1
                    and self.jugador.rect.right > cornisa.rect.left
                    and self.jugador.rect.left < cornisa.rect.right):
                if cornisa.activar():
                    self._eventos.append("cornisa")
                    self._avisar("La madera cruje? ¡salta!", 1.4)

    def _viento_vendaval_actual(self):
        for viento in self.vientos_vendaval:
            if viento.zona.colliderect(self.jugador.rect):
                return viento
        return None

    def _resguardado(self, viento):
        if viento is None:
            return False
        for refugio in self.refugios:
            if refugio.direccion != viento.direccion:
                continue
            if not refugio.zona.colliderect(self.jugador.rect):
                continue
            if self.jugador.rect.top < refugio.rect.top + refugio.margen_cabeza:
                continue
            return True
        return False

    def _aplicar_viento_vendaval(self, dt):
        viento = self._viento_vendaval_actual()
        self.viento_actual = viento
        if viento is None:
            self._frenar_viento(dt, VIENTO_1_3["frenado"])
            return
        resguardado = self._resguardado(viento)
        fuerza = viento.fuerza_suelo if self.jugador.en_piso else viento.fuerza_aire
        if viento.en_rafaga() and not resguardado and fuerza > 0.0:
            limite = viento.extra_suelo if self.jugador.en_piso else viento.extra_aire
            self.viento_vx += viento.direccion * fuerza * dt
            self.viento_vx = limitar(self.viento_vx, -limite, limite)
        else:
            # También frena en las zonas de pausa (fuerza 0) y en los refugios.
            self._frenar_viento(dt, viento.frenado)

        if abs(self.viento_vx) < 0.01:
            self.viento_vx = 0.0
            return
        self.jugador.x += self.viento_vx * dt
        self.jugador.x = limitar(self.jugador.x, 0.0, self.world_ancho - self.jugador.ancho)
        self.jugador.rect.x = round(self.jugador.x)
        for pared in self.paredes:
            if self.jugador.rect.colliderect(pared):
                if self.viento_vx > 0:
                    self.jugador.rect.right = pared.left
                else:
                    self.jugador.rect.left = pared.right
                self.jugador.x = float(self.jugador.rect.x)
                self.viento_vx = 0.0
                break
        self.jugador.x = limitar(self.jugador.x, 0.0, self.world_ancho - self.jugador.ancho)
        self.jugador.rect.x = round(self.jugador.x)

    def _frenar_viento(self, dt, frenado):
        paso = frenado * dt
        if self.viento_vx > 0.0:
            self.viento_vx = max(0.0, self.viento_vx - paso)
        elif self.viento_vx < 0.0:
            self.viento_vx = min(0.0, self.viento_vx + paso)

    def viento_info(self):
        viento = self._viento_vendaval_actual()
        if viento is None:
            return None
        return {
            "direccion": viento.direccion,
            "fase": viento.fase(),
            "resguardado": self._resguardado(viento),
            "velocidad": self.viento_vx,
        }

    def _actualizar_ventilador(self, dt):
        ventilador = self.ventilador
        if ventilador is None:
            return
        if ventilador.apagado > 0:
            ventilador.apagado = max(0.0, ventilador.apagado - dt)
            if ventilador.apagado == 0.0:
                if ventilador.pared not in self.paredes:
                    self.paredes.append(ventilador.pared)
                self._eventos.append("ventilador_on")
                self._avisar("El ventilador volvió a girar", 1.2)

    def _actualizar_enemigos(self, dt):
        for enemigo in self.enemigos:
            if enemigo.tipo == "robot":
                enemigo.actualizar(dt, self.paredes, self.world_ancho)
            else:
                enemigo.actualizar(dt)
            if enemigo.tipo == "robot" and enemigo.estado == "lanzado":
                # La carcasa elimina enemigos a su paso.
                for otro in self.enemigos:
                    if otro is enemigo or not otro.vivo:
                        continue
                    if enemigo.rect.colliderect(otro.rect):
                        otro.vivo = False
                        otro.aplastado = 0.3
                        self._eventos.append("carcasa_enemigo")

    def _efectos_jugador(self):
        for evento in self.jugador.eventos:
            if evento == "aterrizaje":
                self._polvo(7, 1.0)
            elif evento == "resorte":
                self._polvo(12, 1.3)
            elif evento == "salto":
                self._polvo(2, 0.5)
            elif evento == "techo":
                self._polvo(4, 0.7)

    def _polvo(self, cantidad, fuerza):
        for _ in range(cantidad):
            self.particulas.append(Particula(
                self.jugador.rect.centerx + random.uniform(-8, 8),
                self.jugador.rect.bottom,
                random.uniform(-70, 70) * fuerza,
                random.uniform(-100, -20),
                random.uniform(0.25, 0.5),
                random.choice(((212, 176, 144), (184, 138, 108))),
                random.choice((2, 3)), 260,
            ))

    def _actualizar_pasos(self, dt):
        if self.jugador.en_piso and abs(self.jugador.vel_x) > 40:
            self._tiempo_paso -= dt
            if self._tiempo_paso <= 0:
                self._eventos.append("paso")
                self._tiempo_paso = 0.18 if abs(self.jugador.vel_x) > 160 else 0.28
        else:
            self._tiempo_paso = 0.0

    def _actualizar_mensajes(self, dt):
        for mensaje in self.mensajes:
            mensaje["tiempo"] -= dt
        self.mensajes[:] = [m for m in self.mensajes if m["tiempo"] > 0]

    def _actualizar_particulas(self, dt):
        for particula in self.particulas:
            particula.vida -= dt
            particula.x += particula.vel_x * dt
            particula.y += particula.vel_y * dt
            particula.vel_y += particula.gravedad * dt
        self.particulas[:] = [p for p in self.particulas if p.vida > 0]

        for pulso in self.pulsos:
            pulso["tiempo"] += dt
        self.pulsos[:] = [p for p in self.pulsos if p["tiempo"] < 0.35]

    # ----- techos, cajas y secretos --------------------------------------

    def _colision_techos(self):
        if self.jugador.vel_y >= 0:
            return
        for techo in self.techos:
            if getattr(techo, "roto", False):
                continue
            t = techo.rect
            if not (self.jugador.rect.right > t.left
                    and self.jugador.rect.left < t.right):
                continue
            if not (self._top_antes >= t.bottom - 2
                    and self.jugador.rect.top <= t.bottom):
                continue
            if isinstance(techo, TabiqueRompible) and self.tiene_bateria:
                if techo.romper():
                    self._eventos.append("tabique")
                    self._avisar("Tabique roto: la pasarela secreta está arriba", 2.4)
                    self._polvo(12, 1.2)
                return
            self.jugador.y = float(t.bottom)
            self.jugador.rect.y = round(self.jugador.y)
            self.jugador.vel_y = 0.0
            self.jugador.saltando = False
            self.jugador.margen = 0.0
            self._eventos.append("techo")
            return

    def _revisar_cajas(self):
        if self.jugador.vel_y >= 0:
            return
        for caja in self.cajas:
            if caja.abierta:
                continue
            c = caja.rect
            if not (self.jugador.rect.right > c.left
                    and self.jugador.rect.left < c.right):
                continue
            if not (self._top_antes >= c.bottom - 2
                    and self.jugador.rect.top <= c.bottom):
                continue
            contenido = caja.golpear()
            if contenido is None:
                continue
            self._eventos.append("caja")
            if contenido == "guante":
                self.tiene_guante = True
                self._eventos.append("guante")
                self._avisar("GUANTE ELÉCTRICO · pulsa E para disparar", 3.0)
            elif contenido == "bateria":
                self.baterias.append(BateriaSuelta(c.right + 28, c.bottom - 4, vel_x=125.0))
                self._avisar("¡Batería de Alta Carga! Persíguela y recógela", 2.4)
            else:
                self.engranes_sueltos.append(EngraneSuelto(c.right + 18, c.bottom - 10))
                self._avisar("La caja dejó un engrane opcional", 2.0)

    def _revisar_baterias(self):
        for bateria in self.baterias:
            if bateria.recogida:
                continue
            if self.jugador.rect.colliderect(bateria.rect):
                bateria.recogida = True
                self.tiene_bateria = True
                self.bateria_entregada = False
                self.invulnerable = 0.0
                self._eventos.append("bateria")
                self._avisar("BATERÍA DE ALTA CARGA · rompe tabiques y resiste un golpe", 3.0)

    def _recoger_engranes(self):
        for engrane in self.engranes_sueltos:
            if engrane.recogido:
                continue
            if self.jugador.rect.colliderect(engrane.rect):
                engrane.recogido = True
                self.engranes_recogidos += 1
                self._eventos.append("engrane")
                self._avisar(f"Engrane {self.engranes_recogidos}/{self.engranes_total}", 1.4)

    def _revisar_ductos(self):
        for ducto in self.ductos:
            if ducto.peligroso() and ducto.zona.colliderect(self.jugador.rect):
                if self.recibir_dano("chispa"):
                    return

    def _revisar_zona_secreta(self):
        if self.zona_secreta is None or self.zona_secreta.visitada:
            return
        if self.jugador.rect.colliderect(self.zona_secreta.rect):
            self.zona_secreta.visitada = True
            self.ruta_secreta = True
            self._eventos.append("secreto")
            self._avisar("Pasarela de inspección · ruta secreta", 2.4)

    # ----- enemigos -------------------------------------------------------

    def _colisiones_enemigos(self):
        for enemigo in self.enemigos:
            if not enemigo.vivo:
                continue
            if enemigo.tipo == "robot":
                self._colision_robot(enemigo)
                continue
            self._colision_dron(enemigo)

    def _colision_dron(self, enemigo):
        if not self.jugador.rect.colliderect(enemigo.rect):
            return
        pisotón = (self.jugador.vel_y > 0
                   and self._abajo_antes <= enemigo.rect.top + 5
                   and self.jugador.rect.bottom >= enemigo.rect.top)
        if pisotón:
            enemigo.aplastar()
            rebote = -520.0 if enemigo.tipo == "inspeccion" else -340.0
            self.jugador.y = float(enemigo.rect.top - self.jugador.alto)
            self.jugador.rect.y = round(self.jugador.y)
            self.jugador.vel_y = rebote
            self.jugador.en_piso = False
            self.jugador.saltando = False
            self.jugador.margen = 0.0
            self._eventos.append("pisotón")
            return
        self.recibir_dano("dron")

    def _colision_robot(self, robot):
        if robot.estado == "lanzado":
            if robot.dano_armado and self.jugador.rect.colliderect(robot.rect):
                self.recibir_dano("carcasa")
            return
        if robot.estado == "retraido":
            if not self.jugador.rect.colliderect(robot.rect):
                robot.contacto_liberado = True
                return
            if robot.contacto_liberado and robot.lanzar():
                direccion = 1 if self.jugador.rect.centerx < robot.rect.centerx else -1
                robot.vel_x = 330.0 * direccion
                self._eventos.append("robot_lanzado")
                self._avisar("Carcasa lanzada: rebota en la pared y puede volver", 2.0)
            return
        if not self.jugador.rect.colliderect(robot.rect):
            return
        pisotón = (self.jugador.vel_y > 0
                   and self._abajo_antes <= robot.rect.top + 5
                   and self.jugador.rect.bottom >= robot.rect.top)
        if pisotón:
            robot.retraer()
            self.jugador.y = float(robot.rect.top - self.jugador.alto)
            self.jugador.rect.y = round(self.jugador.y)
            self.jugador.vel_y = -300.0
            self.jugador.en_piso = False
            self.jugador.saltando = False
            self.jugador.margen = 0.0
            self._eventos.append("robot_retraido")
            self._avisar("Robot retraído; un contacto nuevo lo lanza", 1.8)
            return
        self.recibir_dano("robot")

    # ----- banderines, meta y cámara -------------------------------------

    def _revisar_banderines(self):
        for banderin in self.banderines:
            if banderin.activo:
                continue
            if (self.jugador.rect.centerx >= banderin.x
                    and abs(self.jugador.rect.bottom - banderin.pie_y) <= 120):
                banderin.activo = True
                self._punto_reaparicion = (banderin.respawn_x,
                                           banderin.respawn_pie_y)
                self._eventos.append("banderin")
                self._avisar("BANDERÍN: punto de control", 2.0)

    def _revisar_meta(self):
        if self.meta is None:
            return
        if self.jugador.rect.colliderect(self.meta.rect):
            self.tiempo_final = self.tiempo
            if self.meta.tipo == "arena":
                self.estado = "arena"
                self._eventos.append("arena")
            else:
                self.estado = "completado"
                self._eventos.append("meta")

    def _colocar_camara_inicial(self):
        self.cam_x = limitar(self.jugador.rect.centerx - 400,
                             0, max(0, self.world_ancho - ANCHO))
        if self.definicion.camara_vertical:
            self.cam_y = limitar(self.jugador.rect.centery - ALTO // 2,
                                 0, max(0, self.mundo_alto - ALTO))
        else:
            self.cam_y = 0.0

    def _colocar_camara_inmediata(self):
        self.cam_x = limitar(self.jugador.rect.centerx - 400,
                             0, max(0, self.world_ancho - ANCHO))
        if self.definicion.camara_vertical:
            self.cam_y = limitar(self.jugador.rect.centery - ALTO // 2,
                                 0, max(0, self.mundo_alto - ALTO))
        else:
            self.cam_y = 0.0

    def _objetivo_camara_y(self):
        if not self.definicion.camara_vertical:
            return 0.0
        jugador = self.jugador
        objetivo = self.cam_y
        if jugador.rect.top - self.cam_y < 150:
            objetivo = jugador.rect.top - 150
        elif jugador.rect.bottom - self.cam_y > 420:
            objetivo = jugador.rect.bottom - 420
        if jugador.vel_y > 120 and not jugador.en_piso:
            objetivo += 55
        return limitar(objetivo, 0, max(0, self.mundo_alto - ALTO))

    def _actualizar_camara(self, dt):
        objetivo_x = limitar(self.jugador.rect.centerx - 400,
                             0, max(0, self.world_ancho - ANCHO))
        if self.cam_snap:
            self.cam_x = float(objetivo_x)
            self.cam_snap = False
        else:
            self.cam_x += (objetivo_x - self.cam_x) * min(1.0, dt * 7.0)

        if not self.definicion.camara_vertical:
            self.cam_y = 0.0
            return
        if self.cam_y_snap:
            self.cam_y = float(self._objetivo_camara_y())
            self.cam_y_snap = False
            return
        objetivo_y = self._objetivo_camara_y()
        self.cam_y += (objetivo_y - self.cam_y) * min(1.0, dt * 6.0)

    def progreso(self):
        return limitar(self.jugador.rect.centerx / max(1, self.world_ancho), 0.0, 1.0)

    def progreso_y(self):
        return limitar(self.jugador.rect.centery / max(1, self.mundo_alto), 0.0, 1.0)

    # ----- pulso conservado para 1-5 -------------------------------------

    def _recoger_guante(self):
        if self.guante_objeto is None or self.guante_objeto.recogido:
            return
        if self.jugador.rect.colliderect(self.guante_objeto.rect()):
            self.guante_objeto.recogido = True
            self.tiene_guante = True
            self._eventos.append("guante")
            self._avisar("GUANTE · pulsa E para emitir el pulso", 2.8)

    def _revisar_pulso(self):
        if not self._pulso_pedido:
            return
        self._pulso_pedido = False
        if not self.tiene_guante or self.pulso_cooldown > 0:
            return
        if self.definicion.id_nivel == "1-5":
            activas = sum(1 for c in self.chispas if c.activa)
            if activas >= 2:
                self._avisar("Máximo dos chispas activas", 1.0)
                return
            self.pulso_cooldown = 0.25
            self.chispas.append(Chispa(self.jugador.rect.centerx,
                                       self.jugador.rect.centery,
                                       self._mirando))
            self._eventos.append("chispa")
            return
        self.pulso_cooldown = 0.35
        self.pulsos.append({"x": self.jugador.rect.centerx,
                            "y": self.jugador.rect.centery,
                            "tiempo": 0.0})
        self._eventos.append("pulso")
        if self.motor is not None and not self.motor.activo:
            if self._cerca(self.motor.rect):
                self.motor.activo = True
                if self.motor.pared in self.paredes:
                    self.paredes.remove(self.motor.pared)
                self._eventos.append("motor")
                self._avisar("Motor activado: paso abierto", 1.6)
        if self.ventilador is not None and self.ventilador.apagado <= 0:
            if self._cerca(self.ventilador.rect):
                self.ventilador.apagado = self.ventilador.duracion
                if self.ventilador.pared in self.paredes:
                    self.paredes.remove(self.ventilador.pared)
                self._eventos.append("ventilador_off")
                self._avisar("Ventilador detenido: cruza ahora", 1.6)

    def _aplicar_extractores(self, dt):
        for extractor in self.extractores:
            if not extractor.activo:
                continue
            if extractor.zona.colliderect(self.jugador.rect):
                self.jugador.x += extractor.direccion * extractor.fuerza * dt
                self.jugador.x = limitar(self.jugador.x, 0.0, self.world_ancho - self.jugador.ancho)
                self.jugador.rect.x = round(self.jugador.x)

    def _revisar_chispas(self):
        for chispa in self.chispas:
            if not chispa.activa:
                continue
            for extractor in self.extractores:
                if chispa.rect.colliderect(extractor.caja):
                    extractor.apagar(3.0)
                    chispa.golpear()
                    self._eventos.append("extractor_off")
                    self._avisar("Extractor apagado 3 s", 1.4)
                    break
            if not chispa.activa:
                continue
            for enemigo in self.enemigos:
                if not enemigo.vivo or not chispa.rect.colliderect(enemigo.rect):
                    continue
                if enemigo.tipo == "robot" and enemigo.estado == "retraido":
                    if enemigo.lanzar():
                        enemigo.vel_x = 330.0 * (1 if chispa.vel_x > 0 else -1)
                        self._eventos.append("robot_lanzado")
                        self._avisar("Carcasa lanzada por la chispa", 1.6)
                    chispa.golpear()
                elif enemigo.tipo in ("limpieza", "inspeccion"):
                    enemigo.aplastar()
                    self._eventos.append("dron_apagado")
                    self._avisar("Dron apagado por la chispa", 1.2)
                    chispa.golpear()
                break
        self.chispas = [c for c in self.chispas if c.activa]

    def _cerca(self, rect):
        distancia = math.hypot(self.jugador.rect.centerx - rect.centerx,
                               self.jugador.rect.centery - rect.centery)
        return distancia <= 120
