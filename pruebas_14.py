"""Pruebas de 1-4 «Luces de Marquesina»: cables, daño y transición."""

import os
import shutil
import sys
import tempfile
from pathlib import Path

BASE = Path(tempfile.mkdtemp(prefix="azoteas_pruebas14_"))
os.environ["APPDATA"] = str(BASE / "roaming")
os.environ["LOCALAPPDATA"] = str(BASE / "local")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import campana_nivel
import escenas
import juego
import niveles_campana
from config_marquesina import CABLE_1_4

DT = 1 / 60
FALLOS = []


def comprobar(condicion, mensaje):
    if condicion:
        print(f"  OK  {mensaje}")
    else:
        FALLOS.append(mensaje)
        print(f"  FALLO  {mensaje}")


def mundo():
    return campana_nivel.MundoCampana(niveles_campana.construir(3))


def probar_cables():
    print("Cables en cortocircuito")
    comprobar(CABLE_1_4 == {"apagado": 1.5, "aviso": 0.5, "encendido": 1.5},
              "los tres tiempos son configurables y suman 3,5 s")
    m = mundo()
    c = m.cables[0]
    x = c.zona.centerx - 12
    m.jugador.colocar(x, 360)
    comprobar(c.zona.colliderect(m.jugador.rect), "Neli está dentro del arco")

    for tiempo, seguro in ((0.05, True), (1.60, True), (2.10, False)):
        m = mundo()
        c = m.cables[0]
        m.jugador.colocar(x, 360)
        c.tiempo = tiempo
        m.actualizar(DT, 0, False)
        golpeado = "cable" in m.eventos() or "golpe" in m.eventos()
        comprobar(golpeado != seguro,
                  f"fase {c.fase()}: {'sin daño' if seguro else 'daña'}")

    m = mundo()
    c = m.cables[0]
    m.jugador.colocar(x, 360)
    m.tiene_bateria = True
    m.invulnerable = 0.0
    c.tiempo = 2.10
    m.actualizar(DT, 0, False)
    comprobar(not m.tiene_bateria, "la batería absorbe el contacto")
    comprobar(m.invulnerable > 1.4, "se conceden 1,5 s de invulnerabilidad")
    comprobar(m.estado == "jugando", "sobrecargada no reaparece")

    m = mundo()
    c = m.cables[0]
    m.jugador.colocar(x, 360)
    m.tiene_bateria = False
    m.invulnerable = 0.0
    c.tiempo = 2.10
    m.actualizar(DT, 0, False)
    comprobar(m.jugador.rect.centerx < 3100, "sin batería reaparece en el banderín")


def probar_arte_y_transicion():
    print("Arte, transición 1-3 -> 1-4 -> 1-5 y comando directo")
    j = juego.Juego(nivel_inicial=2, perfil_temporal=True)
    try:
        m3 = j.escena.mundo
        m3.estado = "completado"
        m3.tiempo_final = 44.0
        j.escena.actualizar(DT)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel), "1-3 termina en resultado")
        j.escena.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        comprobar(isinstance(j.escena, escenas.PartidaNivel) and j.escena.indice == 3,
                  "continuar desde 1-3 abre 1-4")
        j.escena.dibujar(j.lienzo)
        comprobar(True, "1-4 se dibuja sin errores")
        m4 = j.escena.mundo
        comprobar(m4.definicion.objetivo == 50.0, "el HUD del 1-4 muestra 50 s")
        m4.estado = "completado"
        m4.tiempo_final = 50.0
        j.escena.actualizar(DT)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel), "1-4 termina en resultado")
        j.escena.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        comprobar(isinstance(j.escena, escenas.PartidaNivel) and j.escena.indice == 4,
                  "continuar desde 1-4 abre 1-5")
        comprobar(j.perfil_temporal is not None, "se usó perfil temporal")
    finally:
        temporal = j.perfil_temporal
        pygame.quit()
        if temporal is not None:
            shutil.rmtree(temporal, ignore_errors=True)

    original = juego.Juego
    llamadas = []

    class FalsoJuego:
        def __init__(self, *args, **kwargs):
            llamadas.append(kwargs)
            self.perfil_temporal = None

        def bucle(self):
            pass

    juego.Juego = FalsoJuego
    argv = sys.argv
    try:
        for nivel, indice in (("1-3", 2), ("1-4", 3)):
            llamadas.clear()
            sys.argv = ["juego.py", "--probar-nivel", nivel]
            juego.main()
            comprobar(llamadas and llamadas[-1].get("nivel_inicial") == indice,
                      f"--probar-nivel {nivel} abre el índice real")
            comprobar(llamadas and llamadas[-1].get("perfil_temporal") is True,
                      f"--probar-nivel {nivel} usa perfil temporal")
    finally:
        juego.Juego = original
        sys.argv = argv


def main():
    print(f"Perfil temporal: {BASE}")
    try:
        probar_cables()
        probar_arte_y_transicion()
    finally:
        pygame.quit()
        shutil.rmtree(BASE, ignore_errors=True)
    print()
    if FALLOS:
        print(f"FALLOS: {len(FALLOS)}")
        for fallo in FALLOS:
            print(f"  - {fallo}")
        return 1
    print("PRUEBAS 1-4: TODO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

