"""Centinela Chatarra: jefe final de La Última Función.

Robot gigante de seguridad industrial. Seis puntos de vida y dos victorias:
daño (chispas y pisotón en la antena) o la palanca de corte.
"""

import math

import pygame

from movimiento import Jugador, Plataforma

ANCHO = 960
ALTO = 540
VIDA_MAX = 6

SUELO_Y = 460
PLATAFORMA_ALTA = pygame.Rect(235, 380, 110, 14)
PALANCA = pygame.Rect(888, 372, 34, 88)
JEFE_INICIAL = pygame.Rect(636, 286, 142, 174)


class CentinelaChatarra:
    def __init__(self):
        self.suelos = [
            Plataforma(0, SUELO_Y, ANCHO, 80, "arena"),
            Plataforma(PLATAFORMA_ALTA.x, PLATAFORMA_ALTA.y,
                       PLATAFORMA_ALTA.w, PLATAFORMA_ALTA.h, "arena"),
        ]
        self.paredes = [
            pygame.Rect(0, 300, 20, 160),
            pygame.Rect(940, 300, 20, 160),
        ]
        self.jugador = Jugador(110, SUELO_Y)
        self.tiene_guante = True
        self.bateria_entregada = True

        self.vida = VIDA_MAX
        self.vida_max = VIDA_MAX
        self.fase = 1
        self.fase2 = False
        self.tiempo = 0.0
        self.estado = "combate"
        self.victoria_por = None
        self.salud_jugador = 3
        self.invulnerable_jugador = 0.0

        self.jefe_rect = pygame.Rect(JEFE_INICIAL)
        self.paredes.append(self.jefe_rect)
        self.jefe_base_y = float(JEFE_INICIAL.y)
        self.palanca = pygame.Rect(PALANCA)
        self.turbina = False

        self.proyectiles = []
        self.piezas = []
        self.chispas = []
        self.eventos = []
        self._pulso_pedido = False
        self.pulso_cooldown = 0.0
        self.antena_golpeada = False
        self.tiempo_estado = 0.0
        self.estado_ataque = "patrulla"
        self.aviso = ""
        self.aviso_t = 0.0
        self.enfriando = 0.0
        self.parpadeo = 0.0
        self.tiempo_pieza = 0.0
        self.chispas_usadas = 0
        self.dano_por_chispa = 0
        self.dano_por_pisotón = 0

    # ----- entrada --------------------------------------------------------

    def presionar_salto(self):
        if self.estado == "combate":
            self.jugador.presionar_salto()

    def presionar_pulso(self):
        if self.estado == "combate":
            self._pulso_pedido = True

    def reiniciar(self):
        self.__init__()
        self.eventos.append("jefe_reinicio")

    # ----- ataques --------------------------------------------------------

    def _anuncio(self, texto, segundos=0.7):
        self.aviso = texto
        self.aviso_t = segundos

    def _iniciar_ataque(self):
        eleccion = (self.chispas_usadas + int(self.tiempo / 3.0)) % 3
        if eleccion == 0:
            self.estado_ataque = "aviso_salto"
            self._anuncio("SALTO PESADO", 0.7)
        elif eleccion == 1:
            self.estado_ataque = "aviso_bajo"
            self._anuncio("PLASMA BAJA · SALTA", 0.7)
        else:
            self.estado_ataque = "aviso_medio"
            self._anuncio("PLASMA MEDIA · BUSCA ALTURA", 0.7)
        self.tiempo_estado = 0.0

    def _disparar_plasma(self, altura):
        self.proyectiles.append({
            "rect": pygame.Rect(self.jefe_rect.left - 20, altura, 18, 10),
            "vel_x": -330.0,
            "tipo": "plasma",
        })
        self.eventos.append("plasma")

    def _soltar_pieza(self):
        self.piezas.append({
            "x": float(self.jefe_rect.centerx),
            "y": float(self.jefe_rect.top + 10),
            "vx": -180.0 + (self.tiempo_pieza % 1.0) * 80.0,
            "vy": -260.0,
            "rect": pygame.Rect(self.jefe_rect.centerx, self.jefe_rect.top + 10, 16, 16),
        })

    # ----- actualización --------------------------------------------------

    def actualizar(self, dt, direccion, salto_apretado):
        self.eventos = []
        if self.estado != "combate":
            return

        self.tiempo += dt
        self.pulso_cooldown = max(0.0, self.pulso_cooldown - dt)
        self.aviso_t = max(0.0, self.aviso_t - dt)
        if self.aviso_t <= 0:
            self.aviso = ""
        self.invulnerable_jugador = max(0.0, self.invulnerable_jugador - dt)
        self.parpadeo += dt * 7.0

        # Turbina de la fase 2: empuja a Neli hacia la izquierda del arena.
        if self.fase2:
            self.jugador.x = max(20.0, self.jugador.x - 55.0 * dt)
            self.jugador.rect.x = round(self.jugador.x)
            self.tiempo_pieza += dt
            if self.tiempo_pieza >= 1.05:
                self.tiempo_pieza = 0.0
                self._soltar_pieza()

        self.jugador.actualizar(
            dt, direccion, salto_apretado, self.suelos, self.paredes,
            0.0, float(ANCHO),
        )

        # Patrulla visual del jefe.
        centro = 636 + int(math.sin(self.tiempo * 1.5) * 32)
        self.jefe_rect.centerx = centro

        if self.fase2:
            self.jefe_rect.y = int(self.jefe_base_y + math.sin(self.tiempo * 3.0) * 8)
        else:
            self.jefe_rect.y = int(self.jefe_base_y)

        self.tiempo_estado += dt
        if self.estado_ataque == "patrulla" and self.enfriando <= 0:
            if self.tiempo_estado >= 1.4:
                self._iniciar_ataque()
        elif self.estado_ataque.startswith("aviso_"):
            if self.tiempo_estado >= 0.7:
                if self.estado_ataque == "aviso_salto":
                    self.estado_ataque = "salto"
                    self.jefe_rect.y = 70
                    self.jefe_rect.height = 190
                    self.eventos.append("jefe_salto")
                elif self.estado_ataque == "aviso_bajo":
                    self.estado_ataque = "plasma"
                    self._disparar_plasma(432)
                else:
                    self.estado_ataque = "plasma"
                    self._disparar_plasma(394)
                self.tiempo_estado = 0.0
        elif self.estado_ataque == "salto":
            if self.tiempo_estado >= 1.7:
                self.jefe_rect.y = int(self.jefe_base_y)
                self.jefe_rect.height = 174
                self.estado_ataque = "enfriar"
                self.enfriando = 2.0
                self.tiempo_estado = 0.0
                self.antena_golpeada = False
                self._anuncio("MOTORES EN FRÍO · ANTENA EXPUESTA", 1.8)
        elif self.estado_ataque == "plasma":
            if self.tiempo_estado >= 0.55:
                self.estado_ataque = "enfriar"
                self.enfriando = 2.0
                self.tiempo_estado = 0.0
                self.antena_golpeada = False
                self._anuncio("MOTORES EN FRÍO · ANTENA EXPUESTA", 1.8)
        elif self.estado_ataque == "enfriar":
            self.enfriando = max(0.0, self.enfriando - dt)
            if self.enfriando <= 0:
                self.estado_ataque = "patrulla"
                self.tiempo_estado = 0.0

        if self.vida <= 3 and not self.fase2:
            self.fase2 = True
            self.fase = 2
            self.turbina = True
            self._anuncio("FASE 2 · TURBINA Y CHATARRA", 2.0)
            self.eventos.append("fase2")

        # Sincroniza la antena con el jefe.
        self.antena = pygame.Rect(
            self.jefe_rect.left - 36,
            320,
            60, 16,
        )

        self._actualizar_chispas(dt)
        self._actualizar_proyectiles(dt)
        self._actualizar_piezas(dt)
        self._revisar_pulsos()
        self._revisar_antena()
        self._revisar_palanca()
        self._revisar_dano_jugador()

        if self.estado == "combate" and self.salud_jugador <= 0:
            self.estado = "derrota"
            self.eventos.append("derrota_jefe")

    def _revisar_pulsos(self):
        if not self._pulso_pedido:
            return
        self._pulso_pedido = False
        if self.pulso_cooldown > 0:
            return
        activas = sum(1 for c in self.chispas if c["activa"])
        if activas >= 2:
            return
        self.pulso_cooldown = 0.22
        self.chispas.append({
            "rect": pygame.Rect(self.jugador.rect.centerx,
                                self.jugador.rect.centery, 12, 12),
            "vel_x": 470.0,
            "activa": True,
            "vida": 1.8,
        })
        self.chispas_usadas += 1
        self.eventos.append("chispa")

    def _actualizar_chispas(self, dt):
        for chispa in self.chispas:
            if not chispa["activa"]:
                continue
            chispa["vida"] -= dt
            chispa["rect"].x += round(chispa["vel_x"] * dt)
            if chispa["vida"] <= 0 or chispa["rect"].left > ANCHO:
                chispa["activa"] = False
                continue
            if self.vida > 0 and chispa["rect"].colliderect(self.jefe_rect):
                chispa["activa"] = False
                self._dano_jefe("chispa")
        self.chispas = [c for c in self.chispas if c["activa"]]

    def _actualizar_proyectiles(self, dt):
        for p in self.proyectiles:
            p["rect"].x += round(p["vel_x"] * dt)
            if p["rect"].right < -20:
                p["rect"].x = -200
            if p["rect"].colliderect(self.jugador.rect) and self.invulnerable_jugador <= 0:
                p["rect"].x = -200
                self.salud_jugador -= 1
                self.invulnerable_jugador = 0.9
                self.eventos.append("golpe_jefe")
        self.proyectiles = [p for p in self.proyectiles if p["rect"].x > -100]

    def _actualizar_piezas(self, dt):
        for p in self.piezas:
            p["vy"] += 900.0 * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["rect"].x = round(p["x"])
            p["rect"].y = round(p["y"])
            if p["rect"].colliderect(self.jugador.rect) and self.invulnerable_jugador <= 0:
                self.salud_jugador -= 1
                self.invulnerable_jugador = 0.9
                p["y"] = 999
                self.eventos.append("golpe_jefe")
        self.piezas = [p for p in self.piezas if p["y"] < ALTO + 60]

    def _revisar_antena(self):
        if self.enfriando <= 0 or self.antena_golpeada:
            return
        p = self.jugador
        if (p.vel_y > 0 and p.rect.colliderect(self.antena)
                and p.rect.bottom >= self.antena.top):
            self.antena_golpeada = True
            p.vel_y = -360.0
            p.y = float(self.antena.top - p.alto)
            p.rect.y = round(p.y)
            p.en_piso = False
            self._dano_jefe("pisotón")
            self._anuncio("ANTENA GOLPEADA", 1.0)

    def _revisar_palanca(self):
        if self.jugador.rect.colliderect(self.palanca):
            self.estado = "victoria"
            self.victoria_por = "palanca"
            self.eventos.append("palanca")
            self.eventos.append("victoria_jefe")

    def _revisar_dano_jugador(self):
        if self.salud_jugador <= 0:
            self.estado = "derrota"
            self.eventos.append("derrota_jefe")

    def _dano_jefe(self, causa):
        if self.estado != "combate" or self.vida <= 0:
            return
        self.vida -= 1
        if causa == "chispa":
            self.dano_por_chispa += 1
        else:
            self.dano_por_pisotón += 1
        self.eventos.append("golpe_jefe")
        if self.vida <= 0:
            self.estado = "victoria"
            self.victoria_por = "dano"
            self.eventos.append("victoria_jefe")


# Alias de compatibilidad para la escena existente.
CombateJefe = CentinelaChatarra
