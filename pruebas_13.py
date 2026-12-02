"""Pruebas de mecánicas de 1-3 «Cables y Vendaval».

No recorre la ruta completa con un bot; el usuario la juega y la valida a mano.
Comprueba viento expuesto/refugio, salto en calma/favor, cornisas, cadenas de
drones y la transición 1-2 -> 1-3 -> 1-4 con perfil temporal.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

BASE = Path(tempfile.mkdtemp(prefix="azoteas_pruebas13_"))
os.environ["APPDATA"] = str(BASE / "roaming")
os.environ["LOCALAPPDATA"] = str(BASE / "local")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import campana_nivel
import escenas
import juego
import niveles_campana
from campana_nivel import Banderin, DefinicionNivel, VientoVendaval
from movimiento import Plataforma

DT = 1 / 60
FALLOS = []


def comprobar(condicion, mensaje):
    if condicion:
        print(f"  OK  {mensaje}")
    else:
        FALLOS.append(mensaje)
        print(f"  FALLO  {mensaje}")


def mundo():
    return campana_nivel.MundoCampana(niveles_campana.construir(2))


def probar_viento():
    print("Viento expuesto, refugio y salto")
    m = mundo()
    z = m.vientos_vendaval[0]
    z.tiempo = z.calma + z.aviso + 0.1
    m.jugador.colocar(450, 420)
    m.viento_vx = 0
    x0 = m.jugador.rect.centerx
    for _ in range(90):
        m.actualizar(DT, 0, False)
    expuesto = x0 - m.jugador.rect.centerx
    comprobar(expuesto > 60, f"expuesta la ráfaga roja la mueve ({expuesto:.0f} px)")

    z.tiempo = z.calma + z.aviso + 0.1
    m.jugador.colocar(560, 420)
    m.viento_vx = 0
    x0 = m.jugador.rect.centerx
    for _ in range(90):
        m.actualizar(DT, 0, False)
    refugio = x0 - m.jugador.rect.centerx
    comprobar(abs(refugio) < 12, "detrás del tinaco no hay empuje")
    comprobar(m.viento_info()["resguardado"], "el motor reconoce el refugio")

    z.tiempo = z.calma + z.aviso + 0.1
    m.jugador.colocar(800, 420)
    m.viento_vx = 0
    for _ in range(60):
        m.actualizar(DT, 0, False)
    comprobar(not m.viento_info()["resguardado"],
              "el lado de barlovento del mismo tinaco queda expuesto")

    def plataforma_plana():
        piso = Plataforma(0, 420, 4000, 120, "azotea")
        viento = VientoVendaval((0, 0, 4000, 500), 1, 0.0)
        d = DefinicionNivel("test", "test", None, "vendaval", 4000, (100, 420),
                            [piso], [], [], [], [], None, vientos_vendaval=[viento])
        return campana_nivel.MundoCampana(d), viento

    def salto(tiempo_viento):
        m2, v2 = plataforma_plana()
        v2.tiempo = tiempo_viento
        m2.jugador.colocar(100, 420)
        for _ in range(30):
            m2.actualizar(DT, 1, False)
        x0 = m2.jugador.rect.left
        m2.presionar_salto()
        for i in range(120):
            m2.actualizar(DT, 1, i < 40)
            if i > 5 and m2.jugador.en_piso:
                return m2.jugador.rect.left - x0
        return 0

    calma = salto(0.0)
    favor = salto(2.4 + 1.0 + 0.1)
    comprobar(favor > calma + 80,
              f"el salto a favor llega más lejos ({favor} px vs {calma} px en calma)")
    comprobar(favor > calma, "la ráfaga favorable se siente en el salto")


def probar_cornisas():
    print("Cornisas frágiles")
    m = mundo()
    c = m.cornisas[0]
    m.jugador.colocar(c.rect.centerx, c.rect.top - 40)
    for _ in range(20):
        m.actualizar(DT, 0, False)
    comprobar(c.estado == "activa", "se activa al aterrizar")
    for _ in range(20):
        m.actualizar(DT, 0, False)
    comprobar(c.cuenta > 0.2, "la cuenta avanza")
    for _ in range(65):
        m.actualizar(DT, 0, False)
    comprobar(c.estado in ("cayendo", "caida"), "cae tras 1,2 s")
    comprobar(c not in m.suelos, "deja de sostener a Neli")

    m.jugador.colocar(3150, 420)
    m.actualizar(DT, 0, False)
    m.reaparecer()
    comprobar(c.estado == "intacta" and c in m.suelos, "el banderín restaura la cornisa")
    comprobar(all(e.vivo for e in m.enemigos), "el banderín restaura los drones")


def probar_cadenas():
    print("Cadenas de drones")
    m = mundo()
    m.vientos_vendaval = []
    m.jugador.colocar(1900, 420)
    salto = 0
    pisotones = 0
    for _ in range(300):
        d = 1
        if m.jugador.rect.centerx >= 2100 and m.jugador.en_piso and salto == 0:
            m.presionar_salto()
            salto = 30
        m.actualizar(DT, d, salto > 0)
        if salto > 0:
            salto -= 1
        pisotones += sum(1 for e in m.eventos() if e == "pisotón")
        if m.estado != "jugando":
            break
    comprobar(pisotones >= 3, f"puente: tres pisotones ({pisotones})")
    comprobar(m.jugador.rect.centerx > 2800, "puente: llega al descanso")

    m = mundo()
    z = m.vientos_vendaval[3]
    z.tiempo = z.calma + z.aviso + 0.1
    m.jugador.colocar(5000, 420)
    salto = 0
    pisotones = 0
    for _ in range(400):
        d = 1
        if m.jugador.rect.centerx >= 5190 and m.jugador.en_piso and salto == 0:
            m.presionar_salto()
            salto = 30
        m.actualizar(DT, d, salto > 0)
        if salto > 0:
            salto -= 1
        pisotones += sum(1 for e in m.eventos() if e == "pisotón")
        if m.estado != "jugando":
            break
    comprobar(pisotones >= 2, f"final: dos pisotones ({pisotones})")
    comprobar(m.jugador.rect.centerx >= 5880, "final: cruza el abismo con viento a favor")


def _tecla(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


def probar_transicion():
    print("Transición 1-2 -> 1-3 -> 1-4 y comando directo")
    j = juego.Juego(nivel_inicial=1, perfil_temporal=True)
    try:
        m2 = j.escena.mundo
        m2.estado = "completado"
        m2.tiempo_final = 40.0
        j.escena.actualizar(DT)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel), "1-2 termina en resultado")
        j.escena.manejar_evento(_tecla(pygame.K_RETURN))
        comprobar(isinstance(j.escena, escenas.PartidaNivel) and j.escena.indice == 2,
                  "continuar desde 1-2 abre 1-3")
        j.escena.dibujar(j.lienzo)
        comprobar(True, "1-3 se dibuja sin errores")
        m3 = j.escena.mundo
        m3.estado = "completado"
        m3.tiempo_final = 44.0
        j.escena.actualizar(DT)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel), "1-3 termina en resultado")
        j.escena.manejar_evento(_tecla(pygame.K_RETURN))
        comprobar(isinstance(j.escena, escenas.PartidaNivel) and j.escena.indice == 3,
                  "continuar desde 1-3 abre 1-4")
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

        def bucle(self):
            pass

    juego.Juego = FalsoJuego
    argv = sys.argv
    try:
        sys.argv = ["juego.py", "--probar-nivel", "1-3"]
        juego.main()
        comprobar(llamadas and llamadas[-1].get("nivel_inicial") == 2,
                  "--probar-nivel 1-3 abre el índice real")
        comprobar(llamadas and llamadas[-1].get("perfil_temporal") is True,
                  "--probar-nivel usa perfil temporal")
    finally:
        juego.Juego = original
        sys.argv = argv


def main():
    print(f"Perfil temporal: {BASE}")
    try:
        probar_viento()
        probar_cornisas()
        probar_cadenas()
        probar_transicion()
    finally:
        pygame.quit()
        shutil.rmtree(BASE, ignore_errors=True)
    print()
    if FALLOS:
        print(f"FALLOS: {len(FALLOS)}")
        for fallo in FALLOS:
            print(f"  - {fallo}")
        return 1
    print("PRUEBAS 1-3: TODO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
