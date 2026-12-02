"""
Escenas de Azoteas de León
==========================

Menú, selector de niveles, ajustes, controles, partidas, resultados,
jefe y cierre del Mundo 1.

El 1-1 conserva su mundo y su arte (nivel.py / arte.py); se envuelve sin
modificar su recorrido. Los niveles 1-2 a 1-5 usan el motor de campaña.
"""

import pygame

import arte
import campana
import campana_arte
import campana_nivel
import jefe
import nivel
import niveles_campana


class Escena:
    def __init__(self, juego):
        self.juego = juego

    def manejar_evento(self, evento):
        pass

    def actualizar(self, dt):
        pass

    def dibujar(self, pantalla):
        pass


# ---------------------------------------------------------------------------
# Base con pausa compartida
# ---------------------------------------------------------------------------

class EscenaConPausa(Escena):
    OPCIONES_PAUSA = ("REANUDAR", "AJUSTES", "CONTROLES", "VOLVER AL MENÚ")

    def __init__(self, juego):
        super().__init__(juego)
        self.pausa = False
        self.opcion_pausa = 0

    def abrir_pausa(self):
        self.pausa = True
        self.opcion_pausa = 0
        self.juego.sonido.pausar()

    def reanudar(self):
        self.pausa = False
        self.juego.sonido.reanudar()

    def manejar_evento_pausa(self, evento):
        if evento.type != pygame.KEYDOWN:
            return False
        if not self.pausa:
            if evento.key == pygame.K_ESCAPE:
                self.abrir_pausa()
                return True
            return False

        if evento.key == pygame.K_ESCAPE:
            self.reanudar()
            return True
        if evento.key in (pygame.K_UP, pygame.K_w):
            self.opcion_pausa = (self.opcion_pausa - 1) % len(self.OPCIONES_PAUSA)
            self.juego.sonido.evento("menu")
            return True
        if evento.key in (pygame.K_DOWN, pygame.K_s):
            self.opcion_pausa = (self.opcion_pausa + 1) % len(self.OPCIONES_PAUSA)
            self.juego.sonido.evento("menu")
            return True
        if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.juego.sonido.evento("seleccion")
            opcion = self.OPCIONES_PAUSA[self.opcion_pausa]
            if opcion == "REANUDAR":
                self.reanudar()
            elif opcion == "AJUSTES":
                self.juego.cambiar_escena(Ajustes(self.juego, volver=self))
            elif opcion == "CONTROLES":
                self.juego.cambiar_escena(Controles(self.juego, volver=self))
            else:
                self.juego.volver_al_menu()
            return True
        return True

    def dibujar_pausa(self, pantalla):
        campana_arte.dibujar_pausa(pantalla, self.OPCIONES_PAUSA, self.opcion_pausa)


# ---------------------------------------------------------------------------
# Menú principal y navegación
# ---------------------------------------------------------------------------

class MenuPrincipal(Escena):
    def __init__(self, juego):
        super().__init__(juego)
        self.progreso = juego.guardado.progreso()
        self.opciones = self._construir_opciones()
        self.seleccion = 0
        self.aviso_guardado = juego.guardado.consumir_aviso_sesion()
        juego.sonido.iniciar_musica("nivel")

    def _construir_opciones(self):
        if self.progreso == 0:
            return ["JUGAR", "AJUSTES", "SALIR"]
        if self.progreso < campana.TOTAL:
            pendiente = self.juego.guardado.siguiente_pendiente()
            return [f"CONTINUAR ({campana.NIVELES[pendiente].id})", "NIVELES", "AJUSTES", "SALIR"]
        return ["NIVELES", "AJUSTES", "SALIR"]

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key in (pygame.K_UP, pygame.K_w):
            self.seleccion = (self.seleccion - 1) % len(self.opciones)
            self.juego.sonido.evento("menu")
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.seleccion = (self.seleccion + 1) % len(self.opciones)
            self.juego.sonido.evento("menu")
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self._activar()
        elif evento.key == pygame.K_ESCAPE:
            self.juego.salir()

    def _activar(self):
        opcion = self.opciones[self.seleccion]
        self.juego.sonido.evento("seleccion")
        if opcion == "JUGAR":
            self.juego.iniciar_nivel(0)
        elif opcion.startswith("CONTINUAR"):
            indice = self.juego.guardado.siguiente_pendiente()
            if indice is not None:
                self.juego.iniciar_nivel(indice)
        elif opcion == "NIVELES":
            self.juego.cambiar_escena(SelectorNiveles(self.juego))
        elif opcion == "AJUSTES":
            self.juego.cambiar_escena(Ajustes(self.juego, volver=self))
        elif opcion == "SALIR":
            self.juego.salir()

    def actualizar(self, dt):
        if not self.aviso_guardado:
            self.aviso_guardado = self.juego.guardado.consumir_aviso_sesion()

    def dibujar(self, pantalla):
        campana_arte.dibujar_menu(
            pantalla, self.juego.guardado, self.opciones, self.seleccion,
            aviso_guardado=self.aviso_guardado,
        )


class SelectorNiveles(Escena):
    def __init__(self, juego):
        super().__init__(juego)
        self.seleccion = juego.guardado.siguiente_pendiente() or 0

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key in (pygame.K_UP, pygame.K_w):
            self.seleccion = (self.seleccion - 1) % campana.TOTAL
            self.juego.sonido.evento("menu")
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.seleccion = (self.seleccion + 1) % campana.TOTAL
            self.juego.sonido.evento("menu")
        elif evento.key == pygame.K_ESCAPE:
            self.juego.cambiar_escena(MenuPrincipal(self.juego))
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            if self.juego.guardado.desbloqueado(self.seleccion):
                self.juego.sonido.evento("seleccion")
                self.juego.iniciar_nivel(self.seleccion)

    def dibujar(self, pantalla):
        campana_arte.dibujar_selector(pantalla, self.juego.guardado, self.seleccion)


class Ajustes(Escena):
    OPCIONES = ("MÚSICA", "EFECTOS", "PANTALLA COMPLETA", "CONTROLES", "VOLVER")

    def __init__(self, juego, volver):
        super().__init__(juego)
        self.volver = volver
        self.seleccion = 0

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_ESCAPE:
            self.juego.cambiar_escena(self.volver)
            return
        if evento.key in (pygame.K_UP, pygame.K_w):
            self.seleccion = (self.seleccion - 1) % len(self.OPCIONES)
            self.juego.sonido.evento("menu")
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.seleccion = (self.seleccion + 1) % len(self.OPCIONES)
            self.juego.sonido.evento("menu")
        elif self.seleccion in (0, 1):
            delta = 0.0
            if evento.key in (pygame.K_LEFT, pygame.K_a):
                delta = -0.1
            elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                delta = 0.1
            if delta:
                clave = "musica" if self.seleccion == 0 else "efectos"
                self.juego.guardado.ajustar(clave, self.juego.guardado.ajustes[clave] + delta)
                self.juego.aplicar_audio()
                self.juego.sonido.evento("seleccion")
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.juego.sonido.evento("seleccion")
            if self.seleccion == 2:
                self.juego.guardado.ajustar(
                    "pantalla_completa", not self.juego.guardado.ajustes["pantalla_completa"])
                self.juego.aplicar_pantalla_completa()
            elif self.seleccion == 3:
                self.juego.cambiar_escena(Controles(self.juego, volver=self))
            elif self.seleccion == 4:
                self.juego.cambiar_escena(self.volver)

    def dibujar(self, pantalla):
        campana_arte.dibujar_ajustes(pantalla, self.juego.guardado, self.seleccion)


class Controles(Escena):
    def __init__(self, juego, volver):
        super().__init__(juego)
        self.volver = volver

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (
                pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.juego.sonido.evento("seleccion")
            self.juego.cambiar_escena(self.volver)

    def dibujar(self, pantalla):
        campana_arte.dibujar_controles(pantalla)


# ---------------------------------------------------------------------------
# Resultados y cierre
# ---------------------------------------------------------------------------

class ResultadoNivel(Escena):
    def __init__(self, juego, indice, tiempo, titulo, extras=None):
        super().__init__(juego)
        self.indice = indice
        self.titulo = titulo
        self.extras = extras or {}
        self.opciones = ["CONTINUAR", "REPETIR", "MENÚ"]
        self.seleccion = 0
        self.aviso_guardado = juego.guardado.consumir_aviso_sesion()
        info = campana.info(indice)
        self.datos = {
            "progreso": juego.guardado.progreso(),
            "id": info.id,
            "nombre": info.nombre,
            "titulo": titulo,
            "tiempo": tiempo,
            "objetivo": info.objetivo,
            "mejor": juego.guardado.mejor_tiempo(indice) or tiempo,
            "engranes": extras.get("engranes") if extras else None,
            "engranes_total": extras.get("engranes_total") if extras else None,
            "ruta": extras.get("ruta") if extras else None,
            "aviso_guardado": self.aviso_guardado,
        }

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key in (pygame.K_UP, pygame.K_w):
            self.seleccion = (self.seleccion - 1) % len(self.opciones)
            self.juego.sonido.evento("menu")
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.seleccion = (self.seleccion + 1) % len(self.opciones)
            self.juego.sonido.evento("menu")
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.juego.sonido.evento("seleccion")
            opcion = self.opciones[self.seleccion]
            if opcion == "CONTINUAR":
                if self.indice + 1 < campana.TOTAL:
                    self.juego.iniciar_nivel(self.indice + 1)
                else:
                    self.juego.volver_al_menu()
            elif opcion == "REPETIR":
                self.juego.iniciar_nivel(self.indice)
            else:
                self.juego.volver_al_menu()
        elif evento.key == pygame.K_ESCAPE:
            self.juego.volver_al_menu()

    def dibujar(self, pantalla):
        campana_arte.dibujar_resultado(pantalla, self.datos, self.opciones, self.seleccion)


class CierreMundo(Escena):
    """Cierre provisional e independiente del Mundo 1.

    PUNTO DE ENTRADA PARA LA FUTURA CINEMÁTICA
    ==========================================
    Aquí se reemplazará esta pantalla estática por la cinemática. Las cuatro
    fases futuras, en orden, son:
      1. Destello de victoria y detención de la música de combate.
      2. Caminata automática breve de Neli hacia el borde de la azotea con
         cambio de iluminación.
      3. Fundido a negro y paneo vertical sobre una ilustración pixel art de
         León, Guanajuato, con el Arco de la Calzada, el Templo Expiatorio y
         globos aerostáticos.
      4. Créditos, mensaje «¡Gracias por jugar!» y opción de volver al menú.
    En esta entrega no se implementa ninguna de esas cuatro fases: solo el
    estado independiente, el guardado previo, el mensaje y el regreso al menú.
    """

    NOMBRE_ESTADO = "cierre_mundo"

    def __init__(self, juego):
        super().__init__(juego)
        self.bloqueo_entrada = 0.5
        self.ya_salio = False

    def actualizar(self, dt):
        self.bloqueo_entrada = max(0.0, self.bloqueo_entrada - dt)

    def manejar_evento(self, evento):
        if self.ya_salio or evento.type != pygame.KEYDOWN:
            return
        if self.bloqueo_entrada > 0:
            return
        if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.ya_salio = True
            self.juego.sonido.evento("seleccion")
            self.juego.volver_al_menu()

    def dibujar(self, pantalla):
        campana_arte.dibujar_cierre(pantalla, 0)


# ---------------------------------------------------------------------------
# Partida 1-1 (mundo aprobado congelado)
# ---------------------------------------------------------------------------

class Partida1_1(EscenaConPausa):
    def __init__(self, juego):
        super().__init__(juego)
        self.mundo = nivel.Mundo()
        self.transicion = False
        juego.sonido.iniciar_musica("nivel")

    def manejar_evento(self, evento):
        if self.manejar_evento_pausa(evento):
            return
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_r:
            self.mundo.reaparecer()
            self.juego.sonido.evento("reaparecer")
        elif evento.key == pygame.K_SPACE:
            self.mundo.presionar_salto()

    def actualizar(self, dt):
        if self.pausa or self.transicion:
            return
        teclas = pygame.key.get_pressed()
        direccion = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            direccion -= 1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            direccion += 1
        self.mundo.actualizar(dt, direccion, teclas[pygame.K_SPACE])
        for nombre in self.mundo.eventos():
            self.juego.sonido.evento(nombre)

        if self.mundo.estado == "fin":
            self.transicion = True
            self.juego.guardado.completar(0, self.mundo.tiempo_final)
            self.juego.sonido.evento("nivel_completo")
            extras = {
                "engranes": self.mundo.engranes_recogidos,
                "engranes_total": nivel.ENGENES_TOTAL,
                "ruta": self.mundo.etiqueta_ruta(),
            }
            self.juego.cambiar_escena(ResultadoNivel(
                self.juego, 0, self.mundo.tiempo_final, "¡ENTREGADO!", extras))

    def dibujar(self, pantalla):
        arte.dibujar(pantalla, self.mundo, pausa=False, mostrar_final=False)
        if self.pausa:
            self.dibujar_pausa(pantalla)


# ---------------------------------------------------------------------------
# Partidas 1-2 a 1-4 y recorrido de 1-5
# ---------------------------------------------------------------------------

class PartidaNivel(EscenaConPausa):
    def __init__(self, juego, indice):
        super().__init__(juego)
        self.indice = indice
        self.definicion = niveles_campana.construir(indice)
        self.mundo = campana_nivel.MundoCampana(self.definicion)
        self.transicion = False
        juego.sonido.iniciar_musica("nivel")

    def manejar_evento(self, evento):
        if self.manejar_evento_pausa(evento):
            return
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_e:
            self.mundo.presionar_pulso()
        elif evento.key == pygame.K_r:
            self.mundo.reaparecer()
            self.juego.sonido.evento("reaparecer")
        elif evento.key == pygame.K_SPACE:
            self.mundo.presionar_salto()

    def actualizar(self, dt):
        if self.pausa or self.transicion:
            return
        teclas = pygame.key.get_pressed()
        direccion = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            direccion -= 1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            direccion += 1
        self.mundo.actualizar(dt, direccion, teclas[pygame.K_SPACE])
        for nombre in self.mundo.eventos():
            self.juego.sonido.evento(nombre)

        if self.mundo.estado == "completado":
            self.transicion = True
            self.juego.guardado.completar(self.indice, self.mundo.tiempo_final)
            self.juego.sonido.evento("nivel_completo")
            extras = None
            if self.indice == 1:
                extras = {
                    "engranes": self.mundo.engranes_recogidos,
                    "engranes_total": self.mundo.engranes_total,
                    "ruta": "PASARELA" if self.mundo.ruta_secreta else "PASILLO",
                }
            self.juego.cambiar_escena(ResultadoNivel(
                self.juego, self.indice, self.mundo.tiempo_final,
                "¡NIVEL COMPLETADO!", extras))
        elif self.mundo.estado == "arena":
            self.transicion = True
            self.juego.cambiar_escena(CombateJefeEscena(self.juego, self.mundo.tiempo_final))

    def dibujar(self, pantalla):
        campana_arte.dibujar_nivel(pantalla, self.mundo)
        if self.pausa:
            self.dibujar_pausa(pantalla)


# ---------------------------------------------------------------------------
# Combate del jefe
# ---------------------------------------------------------------------------

class CombateJefeEscena(EscenaConPausa):
    def __init__(self, juego, tiempo_recorrido):
        super().__init__(juego)
        self.tiempo_recorrido = tiempo_recorrido
        self.combate = jefe.CombateJefe()
        self.derrota = False
        self.seleccion_derrota = 0
        self.transicion = False
        juego.sonido.iniciar_musica("jefe")

    def manejar_evento(self, evento):
        if self.derrota:
            if evento.type != pygame.KEYDOWN:
                return
            if evento.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.seleccion_derrota = 1 - self.seleccion_derrota
                self.juego.sonido.evento("menu")
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.juego.sonido.evento("seleccion")
                if self.seleccion_derrota == 0:
                    self.combate.reiniciar()
                    self.derrota = False
                    self.juego.sonido.iniciar_musica("jefe")
                else:
                    self.juego.volver_al_menu()
            elif evento.key == pygame.K_ESCAPE:
                self.juego.volver_al_menu()
            return

        if self.manejar_evento_pausa(evento):
            return
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_e:
            self.combate.presionar_pulso()
        elif evento.key == pygame.K_SPACE:
            self.combate.presionar_salto()

    def actualizar(self, dt):
        if self.pausa or self.derrota or self.transicion:
            return
        teclas = pygame.key.get_pressed()
        direccion = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            direccion -= 1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            direccion += 1
        self.combate.actualizar(dt, direccion, teclas[pygame.K_SPACE])
        for nombre in self.combate.eventos:
            self.juego.sonido.evento(nombre)

        if self.combate.estado == "derrota":
            self.derrota = True
            self.juego.sonido.detener_musica()
            self.juego.sonido.evento("derrota_jefe")
        elif self.combate.estado == "victoria" and not self.transicion:
            self.transicion = True
            self.juego.entrar_cierre_mundo(self.tiempo_recorrido)

    def dibujar(self, pantalla):
        campana_arte.dibujar_jefe(pantalla, self.combate, self.derrota, self.seleccion_derrota)
        if self.pausa:
            self.dibujar_pausa(pantalla)
