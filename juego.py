r"""
AZOTEAS DE LEÓN — aplicación de la campaña
==========================================

Ejecutar desde VS Code:
    .\.venv\Scripts\python.exe juego.py

Controles:
    ← → o A D   mover / tomar carrera
    ESPACIO     saltar (toque bajo, mantener alto)
    E           pulso del guante en 1-5 y en el jefe
    R           volver al último banderín
    ESC         pausa

El 1-1 conserva su mundo y su arte aprobados. Los niveles 1-2 a 1-5 usan
el motor de campaña. El guardado vive en %APPDATA%\\AzoteasDeLeon.
"""

import argparse
import shutil
import tempfile
from pathlib import Path

import pygame

import arte
import audio
import campana
import escenas
import guardado

ANCHO = 960
ALTO = 540
FPS = 60


class Juego:
    def __init__(self, nivel_inicial=None, perfil_temporal=False, desde_jefe=False):
        pygame.mixer.pre_init(audio.FRECUENCIA_MUESTREO, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Azoteas de León")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.lienzo = pygame.Surface((ANCHO, ALTO)).convert()
        self.reloj = pygame.time.Clock()
        self.corriendo = True
        self.perfil_temporal = None

        arte.iniciar_fuentes()
        if perfil_temporal:
            base = Path(tempfile.mkdtemp(prefix="azoteas_probar_"))
            self.perfil_temporal = base
            self.guardado = guardado.Guardado(
                base / "Roaming" / "AzoteasDeLeon" / "guardado.json",
                base / "Local" / "AzoteasDeLeon" / "guardado.json",
            )
        else:
            self.guardado = guardado.Guardado()
        self.sonido = audio.crear_audio()
        self.aplicar_audio()
        self.aplicar_pantalla_completa(guardar=False)

        if desde_jefe:
            self.cambiar_escena(escenas.CombateJefeEscena(self, 0.0))
        elif nivel_inicial is None:
            self.escena = escenas.MenuPrincipal(self)
        else:
            self.iniciar_nivel(nivel_inicial)

    # ----- navegación y servicios ----------------------------------------

    def cambiar_escena(self, escena):
        self.escena = escena

    def iniciar_nivel(self, indice):
        if indice == 0:
            self.cambiar_escena(escenas.Partida1_1(self))
        else:
            self.cambiar_escena(escenas.PartidaNivel(self, indice))

    def volver_al_menu(self):
        self.cambiar_escena(escenas.MenuPrincipal(self))

    def entrar_cierre_mundo(self, tiempo_recorrido):
        """Punto de entrada real al cierre del Mundo 1.

        Guarda el 1-5 antes de que la escena espere cualquier acción.
        La lógica del jefe no conoce ni el guardado ni esta transición.
        """
        self.guardado.completar(4, tiempo_recorrido)
        self.sonido.detener_musica()
        self.cambiar_escena(escenas.CierreMundo(self))

    def salir(self):
        self.corriendo = False

    # ----- ajustes --------------------------------------------------------

    def aplicar_audio(self):
        self.sonido.set_volumen_musica(self.guardado.ajustes["musica"])
        self.sonido.set_volumen_efectos(self.guardado.ajustes["efectos"])

    def aplicar_pantalla_completa(self, guardar=True):
        completa = bool(self.guardado.ajustes["pantalla_completa"])
        try:
            if completa:
                self.pantalla = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        except pygame.error:
            self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
            self.guardado.ajustes["pantalla_completa"] = False
        if guardar:
            self.guardado.guardar()

    # ----- bucle ----------------------------------------------------------

    def presentar(self):
        ancho, alto = self.pantalla.get_size()
        if (ancho, alto) == (ANCHO, ALTO):
            self.pantalla.blit(self.lienzo, (0, 0))
        else:
            escala = min(ancho / ANCHO, alto / ALTO)
            destino_w = max(1, int(ANCHO * escala))
            destino_h = max(1, int(ALTO * escala))
            imagen = pygame.transform.scale(self.lienzo, (destino_w, destino_h))
            self.pantalla.fill((0, 0, 0))
            self.pantalla.blit(imagen, ((ancho - destino_w) // 2,
                                        (alto - destino_h) // 2))
        pygame.display.flip()

    def bucle(self):
        while self.corriendo:
            dt = min(self.reloj.tick(FPS) / 1000.0, 1.0 / 30.0)
            if dt <= 0:
                dt = 1.0 / 60.0

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.corriendo = False
                else:
                    self.escena.manejar_evento(evento)

            if not self.corriendo:
                break
            self.escena.actualizar(dt)
            self.escena.dibujar(self.lienzo)
            self.presentar()

        self.sonido.detener_musica()
        pygame.quit()
        if self.perfil_temporal is not None:
            shutil.rmtree(self.perfil_temporal, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description="Azoteas de León")
    parser.add_argument(
        "--probar-nivel", metavar="ID",
        help="abre un nivel de campaña con perfil temporal, por ejemplo 1-2, 1-3 o 1-5",
    )
    parser.add_argument(
        "--desde-jefe", action="store_true",
        help="con --probar-nivel 1-5, empieza en la arena con el guante",
    )
    parser.add_argument(
        "--probar-ending", action="store_true",
        help="abre la cinemática de cierre con un perfil temporal",
    )
    args = parser.parse_args()

    if args.probar_ending:
        if args.probar_nivel or args.desde_jefe:
            parser.error("--probar-ending no se combina con los otros modos")
        j = Juego(perfil_temporal=True)
        for indice in range(4):
            j.guardado.completar(indice, 30.0)
        j.entrar_cierre_mundo(45.0)
        j.bucle()
        return

    if args.probar_nivel:
        ids = {info.id: info.indice for info in campana.NIVELES}
        if args.probar_nivel not in ids:
            parser.error("nivel desconocido; usa 1-1, 1-2, 1-3, 1-4 o 1-5")
        if args.desde_jefe and args.probar_nivel != "1-5":
            parser.error("--desde-jefe solo se combina con --probar-nivel 1-5")
        Juego(
            nivel_inicial=ids[args.probar_nivel],
            perfil_temporal=True,
            desde_jefe=args.desde_jefe,
        ).bucle()
        return
    Juego().bucle()


if __name__ == "__main__":
    main()
