"""
El nivel completo de Azoteas de León
====================================

Aquí viven los datos del recorrido, la cámara, los engranes, el banderín,
la caída a la pasarela, el letrero y el final. No dibuja ni suena:
de eso se encargan arte.py y audio.py.

El movimiento es el del prototipo aprobado (movimiento.py).
"""

import math
import random

import pygame

from movimiento import Jugador, Plataforma, VELOCIDAD_MAX

# ---------------------------------------------------------------------------
# Medidas del mundo
# ---------------------------------------------------------------------------

ANCHO = 960
ALTO = 540

MUNDO_ANCHO = 4900
MUNDO_ALTO = 540

TECHO_INICIO = 420
PASARELA_Y = 500
TERRAZA_Y = 460

X_INICIO = 100
X_BANDERIN = 1700
X_GAP_2 = 1860
X_FORK = 2500
X_TERRAZA = 4060
X_LETRERO = 4460
X_SOCKET = 4230

ENGENES_TOTAL = 6
TIEMPO_TOTAL_ENCENDIDO = 2.8


def limitar(valor, minimo, maximo):
    return max(minimo, min(valor, maximo))


def formatear_tiempo(segundos):
    minutos = int(segundos // 60)
    resto = segundos - minutos * 60
    return f"{minutos}:{resto:04.1f}"


# ---------------------------------------------------------------------------
# Cosas del nivel
# ---------------------------------------------------------------------------

class Banderin:
    def __init__(self, x, pie_y):
        self.x = x
        self.pie_y = pie_y
        self.activo = False
        self.tiempo = 0.0

    def activar(self):
        self.activo = True

    def actualizar(self, dt):
        self.tiempo += dt


class Engrane:
    def __init__(self, x, y):
        self.x = x
        self.base_y = float(y)
        self.y = float(y)
        self.recogido = False
        self.angulo = 0.0
        self.tiempo = random.random() * 6.0

    def actualizar(self, dt):
        self.tiempo += dt
        self.y = self.base_y + math.sin(self.tiempo * 2.8) * 4.0
        self.angulo += dt * 90.0

    def rect(self):
        return pygame.Rect(round(self.x - 18), round(self.y - 18), 36, 36)


class Paloma:
    def __init__(self, x, pie_y):
        self.x = float(x)
        self.y = float(pie_y)
        self.posada = True
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.tiempo = 0.0

    def espantar(self):
        if self.posada:
            self.posada = False
            self.vel_x = random.uniform(-30, 40)
            self.vel_y = random.uniform(-130, -80)
            self.tiempo = 2.6

    def actualizar(self, dt):
        if not self.posada:
            self.tiempo -= dt
            self.x += self.vel_x * dt
            self.y += self.vel_y * dt
            self.vel_y += 80 * dt


class Gato:
    def __init__(self, x, pie_y):
        self.x = float(x)
        self.pie_y = float(pie_y)
        self.despierto = False
        self.tiempo = 0.0

    def despertar(self):
        if not self.despierto:
            self.despierto = True
            self.tiempo = 1.8

    def actualizar(self, dt):
        if self.despierto and self.tiempo > 0:
            self.tiempo -= dt


class DonChuy:
    def __init__(self, x, pie_y):
        self.x = float(x)
        self.pie_y = float(pie_y)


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


class Hoja:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vel_x = random.uniform(-90, -40)
        self.vel_y = random.uniform(-25, 25)
        self.tiempo = random.random() * 3.0
        self.color = random.choice(((206, 140, 70), (160, 94, 62), (226, 178, 86)))


# ---------------------------------------------------------------------------
# El mundo
# ---------------------------------------------------------------------------

class Mundo:
    def __init__(self):
        self.suelos = []
        self.paredes = []
        self._construir_geometria()

        self.jugador = Jugador(X_INICIO, TECHO_INICIO)
        self.cam_x = 0.0
        self.cam_snap = True

        self.tiempo = 0.0
        self.tiempo_final = 0.0
        self.estado = "jugando"
        self.fade = 0.0
        self.mensajes = []
        self.particulas = []
        self.hojas = []
        self._tiempo_hoja = 0.0
        self._tiempo_viento = 0.0
        self._tiempo_palomas = 0.0
        self._tiempo_aviso_viento = 0.0
        self._tiempo_paso = 0.0
        self._eventos = []

        self.bateria = True
        self.bateria_entregada = False
        self.engranes_recogidos = 0
        self.ruta = ""

        self.banderin = Banderin(X_BANDERIN, TECHO_INICIO)
        self.punto_reaparicion = (X_INICIO, TECHO_INICIO)

        self.engranes = [
            Engrane(2600, 265), Engrane(2700, 265),
            Engrane(2960, 235),
            Engrane(3220, 255), Engrane(3320, 255),
            Engrane(3570, 225),
        ]

        self.palomas = [
            Paloma(3230, 320), Paloma(3270, 320), Paloma(3360, 320),
        ]
        self.gato = Gato(3300, PASARELA_Y)
        self.don_chuy = DonChuy(2800, PASARELA_Y)

        self.zona_viento = pygame.Rect(3340, 240, 170, 240)
        self.zona_socket = pygame.Rect(4180, 320, 120, 140)

        self.letras_encendidas = 0
        self.focos_encendidos = 0
        self.fase_encendido = 0.0
        self.parpadeo = 0.0
        self.encendido_terminado = False
        self.tiempo_foco = 0.0

        self.dialogo_don_chuy = False
        self._avisar("OBJETIVO: lleva la batería al letrero LEÓN", 4.2)

    # ----- geometría ------------------------------------------------------

    def _construir_geometria(self):
        # Techos y pasarela
        self.suelos.append(Plataforma(0, TECHO_INICIO, 900, 120, "techo"))
        self.suelos.append(Plataforma(964, TECHO_INICIO, 896, 120, "techo"))
        self.suelos.append(Plataforma(1988, TECHO_INICIO, 512, 120, "techo"))
        self.suelos.append(Plataforma(2440, PASARELA_Y, 1620, 16, "pasarela"))
        self.suelos.append(Plataforma(X_TERRAZA, TERRAZA_Y, 840, 80, "terraza"))

        # Toldo de rescate del primer hueco
        self.suelos.append(Plataforma(880, 480, 104, 12, "toldo_rescate", resorte=True))

        # Cajas de práctica (el jugador se sube a ellas)
        self._caja(430, 380, 70, 40, "caja")
        self._caja(540, 340, 64, 80, "tinaco")

        # Cajas para subir a la ruta de los toldos
        self._caja(2320, 380, 120, 40, "caja")

        # Toldos de la ruta alta
        self.suelos.append(Plataforma(2540, 330, 220, 12, "toldo"))
        self.suelos.append(Plataforma(2860, 300, 220, 12, "toldo"))
        self.suelos.append(Plataforma(3160, 320, 220, 12, "toldo"))
        self.suelos.append(Plataforma(3460, 290, 220, 12, "toldo"))
        self.suelos.append(Plataforma(3760, 320, 220, 12, "toldo"))

        # Gato dormido en la pasarela: pequeño obstáculo saltable
        self._caja(3280, 484, 40, 16, "gato")

        # Paredes
        self.paredes.append(pygame.Rect(0, 320, 20, 100))          # inicio
        self.paredes.append(pygame.Rect(4880, 340, 20, 120))       # final
        self.paredes.append(pygame.Rect(2440, 430, 20, 70))        # borde izq. pasarela
        self.paredes.append(pygame.Rect(964, 420, 12, 100))        # borde lejano hueco 1
        self.paredes.append(pygame.Rect(1988, 420, 12, 100))       # borde lejano hueco 2

    def _caja(self, x, y, ancho, alto, tipo):
        self.suelos.append(Plataforma(x, y, ancho, alto, tipo))
        self.paredes.append(pygame.Rect(x, y, ancho, alto))

    def _avisar(self, texto, duracion=2.0):
        self.mensajes.append({"texto": texto, "tiempo": duracion})

    # ----- eventos que el juego convierte en sonido -----------------------

    def eventos(self):
        # El jugador limpia sus eventos en cada actualización; el mundo los
        # copia a su propia lista para que juego.py los pueda leer después.
        return list(self._eventos)

    # ----- entrada --------------------------------------------------------

    def presionar_salto(self):
        if self.estado == "jugando":
            self.jugador.presionar_salto()

    def reaparecer(self):
        if self.estado != "jugando":
            return
        x, pie = self.punto_reaparicion
        self.jugador.colocar(x, pie)
        self.cam_snap = True
        self.fade = 1.0
        self._eventos.append("reaparecer")

    # ----- actualización --------------------------------------------------

    def actualizar(self, dt, direccion, salto_apretado):
        self._eventos = []
        self._actualizar_mensajes(dt)
        if self.fade > 0:
            self.fade = max(0.0, self.fade - dt * 2.4)

        if self.estado == "jugando":
            self.tiempo += dt
            self.jugador.actualizar(
                dt, direccion, salto_apretado, self.suelos, self.paredes,
                0.0, float(MUNDO_ANCHO),
            )
            self._eventos.extend(self.jugador.eventos)
            self._efectos_jugador()
            self._actualizar_pasos(dt)

            self._actualizar_objetos(dt)
            self._recoger_engranes()
            self._revisar_banderin()
            self._revisar_viento(dt)
            self._revisar_gato()
            self._revisar_palomas()
            self._registrar_ruta()

            if self.jugador.rect.top > ALTO + 80:
                self.reaparecer()
            elif (self.jugador.en_piso
                  and abs(self.jugador.rect.bottom - TERRAZA_Y) <= 1
                  and self.jugador.rect.colliderect(self.zona_socket)):
                self._iniciar_encendido()
        elif self.estado == "encendiendo":
            self._actualizar_encendido(dt)
            self._actualizar_objetos(dt)
        else:
            self._actualizar_objetos(dt)

        self._actualizar_particulas(dt)
        self._actualizar_camara(dt)

    def _actualizar_objetos(self, dt):
        self._tiempo_palomas = max(0.0, self._tiempo_palomas - dt)
        for engrane in self.engranes:
            if not engrane.recogido:
                engrane.actualizar(dt)
        for paloma in self.palomas:
            paloma.actualizar(dt)
        self.gato.actualizar(dt)
        self.banderin.actualizar(dt)
        self._generar_hojas(dt)

    def _actualizar_mensajes(self, dt):
        for mensaje in self.mensajes:
            mensaje["tiempo"] -= dt
        self.mensajes[:] = [m for m in self.mensajes if m["tiempo"] > 0]

    def _actualizar_pasos(self, dt):
        if self.jugador.en_piso and abs(self.jugador.vel_x) > 40:
            self._tiempo_paso -= dt
            if self._tiempo_paso <= 0:
                self._eventos.append("paso")
                self._tiempo_paso = 0.18 if abs(self.jugador.vel_x) > 160 else 0.28
        else:
            self._tiempo_paso = 0.0

    def _efectos_jugador(self):
        for evento in self.jugador.eventos:
            if evento == "aterrizaje":
                for _ in range(7):
                    self.particulas.append(Particula(
                        self.jugador.rect.centerx + random.uniform(-8, 8),
                        self.jugador.rect.bottom,
                        random.uniform(-70, 70),
                        random.uniform(-100, -25),
                        random.uniform(0.25, 0.5),
                        random.choice(((212, 176, 144), (184, 138, 108))),
                        random.choice((2, 3)), 260,
                    ))
            elif evento == "resorte":
                for _ in range(14):
                    self.particulas.append(Particula(
                        self.jugador.rect.centerx + random.uniform(-12, 12),
                        self.jugador.rect.bottom - 6,
                        random.uniform(-120, 120),
                        random.uniform(-160, -50),
                        random.uniform(0.3, 0.6),
                        random.choice(((247, 216, 152), (255, 238, 188))),
                        2, 180,
                    ))
            elif evento == "salto":
                for _ in range(3):
                    self.particulas.append(Particula(
                        self.jugador.rect.centerx + random.uniform(-6, 6),
                        self.jugador.rect.bottom,
                        random.uniform(-35, 35),
                        random.uniform(-50, -10),
                        0.25, (206, 172, 146), 2, 220,
                    ))

    def _actualizar_particulas(self, dt):
        for particula in self.particulas:
            particula.vida -= dt
            particula.x += particula.vel_x * dt
            particula.y += particula.vel_y * dt
            particula.vel_y += particula.gravedad * dt
        self.particulas[:] = [p for p in self.particulas if p.vida > 0]

        for hoja in self.hojas:
            hoja.x += hoja.vel_x * dt
            hoja.y += hoja.vel_y * dt
            hoja.tiempo += dt
            hoja.y += math.sin(hoja.tiempo * 8) * 0.6
        self.hojas[:] = [h for h in self.hojas if h.x > 3200]

    def _generar_hojas(self, dt):
        self._tiempo_hoja -= dt
        if self._tiempo_hoja <= 0 and self.jugador.rect.centerx > 3000:
            self._tiempo_hoja = 0.16
            self.hojas.append(Hoja(random.uniform(3420, 3520), random.uniform(280, 470)))
            if len(self.hojas) > 30:
                self.hojas.pop(0)

    def _recoger_engranes(self):
        for engrane in self.engranes:
            if engrane.recogido:
                continue
            if engrane.rect().colliderect(self.jugador.rect):
                engrane.recogido = True
                self.engranes_recogidos += 1
                self._eventos.append("engrane")
                self._avisar(f"Engrane {self.engranes_recogidos}/{ENGENES_TOTAL}", 1.2)
                for _ in range(12):
                    self.particulas.append(Particula(
                        engrane.x, engrane.y,
                        random.uniform(-90, 90), random.uniform(-130, 20),
                        random.uniform(0.3, 0.7), (247, 196, 86), 3, 260,
                    ))

    def _revisar_banderin(self):
        if self.banderin.activo:
            return
        if self.jugador.rect.centerx >= X_BANDERIN - 20:
            self.banderin.activar()
            self.punto_reaparicion = (X_BANDERIN + 20, TECHO_INICIO)
            self._eventos.append("banderin")
            self._avisar("BANDERÍN: punto de control", 2.5)

    def _revisar_viento(self, dt):
        self._tiempo_viento = max(0.0, self._tiempo_viento - dt)
        en_zona = self.zona_viento.colliderect(self.jugador.rect)
        if en_zona and not self.jugador.en_piso and self.jugador.rect.centery < 480:
            self.jugador.vel_x = max(-VELOCIDAD_MAX - 40, self.jugador.vel_x - 300 * dt)
            if self._tiempo_viento <= 0:
                self._tiempo_viento = 2.5
                self._eventos.append("viento")
            self._tiempo_aviso_viento = max(0.0, self._tiempo_aviso_viento - dt)
            if self._tiempo_aviso_viento <= 0:
                self._avisar("VIENTO: mantén la carrera", 0.9)
                self._tiempo_aviso_viento = 1.8

    def _revisar_gato(self):
        if abs(self.jugador.rect.centerx - self.gato.x) < 90 and not self.gato.despierto:
            self.gato.despertar()
            self._eventos.append("gato")
            self._avisar("Frijol se despertó", 1.2)

    def _revisar_palomas(self):
        if abs(self.jugador.rect.centerx - 3300) < 90:
            for paloma in self.palomas:
                paloma.espantar()
            if any(not p.posada for p in self.palomas) and self._tiempo_palomas <= 0:
                self._tiempo_palomas = 2.0
                self._eventos.append("palomas")

    def _registrar_ruta(self):
        if not self.jugador.en_piso:
            return
        for plataforma in self.suelos:
            p = plataforma.rect
            if (abs(p.top - self.jugador.rect.bottom) <= 1
                    and self.jugador.rect.right > p.left
                    and self.jugador.rect.left < p.right):
                if plataforma.tipo == "pasarela":
                    if self.ruta == "":
                        self.ruta = "pasarela"
                    elif self.ruta == "toldos":
                        self.ruta = "mixta"
                elif plataforma.tipo == "toldo":
                    if self.ruta == "":
                        self.ruta = "toldos"
                    elif self.ruta == "pasarela":
                        self.ruta = "mixta"
                break

    # ----- cámara ---------------------------------------------------------

    def _objetivo_camara(self):
        if self.estado in ("encendiendo", "fin"):
            return MUNDO_ANCHO - ANCHO
        return limitar(self.jugador.rect.centerx - 400, 0, MUNDO_ANCHO - ANCHO)

    def _actualizar_camara(self, dt):
        objetivo = self._objetivo_camara()
        if self.cam_snap:
            self.cam_x = float(objetivo)
            self.cam_snap = False
        else:
            self.cam_x += (objetivo - self.cam_x) * min(1.0, dt * 7.0)

    # ----- final ----------------------------------------------------------

    def _iniciar_encendido(self):
        self.estado = "encendiendo"
        self.bateria_entregada = True
        self.tiempo_final = self.tiempo
        self.fase_encendido = 0.0
        self.letras_encendidas = 0
        self.focos_encendidos = 0
        self.encendido_terminado = False
        self.jugador.vel_x = 0.0
        self.jugador.vel_y = 0.0
        self._eventos.append("enchufe")
        self._avisar("Conectando la batería...", 1.5)

    def _actualizar_encendido(self, dt):
        self.fase_encendido += dt
        self.parpadeo += dt * 14
        fase = self.fase_encendido

        umbrales = (0.65, 0.95, 1.25, 1.55)
        while self.letras_encendidas < 4 and fase > umbrales[self.letras_encendidas]:
            self.letras_encendidas += 1
            self._eventos.append("letra")

        if fase > 1.9 and fase < 2.55:
            self.tiempo_foco -= dt
            if self.tiempo_foco <= 0 and self.focos_encendidos < self.engranes_recogidos:
                self.focos_encendidos += 1
                self._eventos.append("foco")
                self.tiempo_foco = 0.1

        if fase >= TIEMPO_TOTAL_ENCENDIDO and not self.encendido_terminado:
            self.encendido_terminado = True
            self.estado = "fin"
            self._eventos.append("victoria")
            self._avisar("¡ENTREGADO!", 10.0)
            for _ in range(24):
                self.particulas.append(Particula(
                    X_LETRERO + random.uniform(-180, 260), 300,
                    random.uniform(-120, 120), random.uniform(-180, -20),
                    random.uniform(0.6, 1.2), (247, 196, 86), 3, 180,
                ))

    # ----- datos para dibujar --------------------------------------------

    def progreso(self):
        return limitar((self.jugador.rect.centerx - X_INICIO) / (X_SOCKET - X_INICIO), 0.0, 1.0)

    def etiqueta_ruta(self):
        return {"toldos": "TOLDOS", "pasarela": "PASARELA", "mixta": "MIXTA"}.get(self.ruta, "—")
