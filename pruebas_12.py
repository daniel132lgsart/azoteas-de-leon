"""Pruebas específicas del rediseño de 1-2.

Incluye la ruta inferior completa con controles reales, la caja de batería,
la rotura del tabique, la pasarela secreta, la carcasa del robot, el
banderín/cámara vertical, el resultado con extras y la transición
1-1 -> 1-2 -> 1-3 con perfil temporal.

No toca el guardado real: APPDATA y LOCALAPPDATA se redirigen a una
carpeta temporal antes de importar juego.py.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

BASE_TEMPORAL = Path(tempfile.mkdtemp(prefix="azoteas_pruebas12_"))
os.environ["APPDATA"] = str(BASE_TEMPORAL / "roaming")
os.environ["LOCALAPPDATA"] = str(BASE_TEMPORAL / "local")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import bots_12
import campana
import campana_nivel
import escenas
import juego
import niveles_campana

DT = 1 / 60
FALLOS = []


def comprobar(condicion, mensaje):
    if condicion:
        print(f"  OK  {mensaje}")
    else:
        FALLOS.append(mensaje)
        print(f"  FALLO  {mensaje}")


def mundo():
    return campana_nivel.MundoCampana(niveles_campana.construir(1))


# ---------------------------------------------------------------------------
# Ruta inferior completa
# ---------------------------------------------------------------------------

def probar_ruta_inferior():
    print("Ruta inferior completa")
    m = bots_12.bot_inferior()
    comprobar(m.estado == "completado", f"1-2 ruta inferior completa (estado {m.estado})")
    comprobar(35.0 <= m.tiempo_final <= 45.0,
              f"1-2 ruta inferior en 35-45 s ({m.tiempo_final:.2f} s)")
    comprobar(not m.tiene_bateria, "1-2 ruta inferior sin batería")
    comprobar(not m.ruta_secreta, "1-2 ruta inferior sin pasarela")
    comprobar(m.banderines[0].activo, "1-2 banderín de la torre activado")
    comprobar(m.engranes_total == 5, "1-2 total de engranes = 5")
    return m


# ---------------------------------------------------------------------------
# Caja de batería, tabique y pasarela
# ---------------------------------------------------------------------------

def probar_bateria_y_tabique():
    print("Batería, tabique y pasarela secreta")

    # El jugador se coloca bajo la caja y mantiene el salto para golpearla.
    m = mundo()
    m.jugador.colocar(547, 1500)
    m.presionar_salto()
    for _ in range(25):
        m.actualizar(DT, 0, True)
    comprobar(m.cajas[0].abierta, "la caja «?» se abre desde abajo")
    comprobar(len(m.baterias) == 1, "la caja expulsa una batería")
    for _ in range(120):
        m.actualizar(DT, 1, False)
        if m.tiene_bateria:
            break
    comprobar(m.tiene_bateria, "Neli recoge la batería que cae y se desliza")
    comprobar(not m.bateria_entregada, "el estado pasa a batería en mochila")

    # Sin batería el tabique no se rompe.
    m0 = mundo()
    m0.jugador.colocar(3576, 600)
    m0.presionar_salto()
    for _ in range(25):
        m0.actualizar(DT, 1, True)
    comprobar(not m0.tabiques[0].roto, "sin batería el tabique no se rompe")
    comprobar(not m0.ruta_secreta, "sin batería no se entra a la pasarela")

    # Con batería se rompe, se sube a la pasarela y se llega a la puerta.
    m2 = mundo()
    m2.jugador.colocar(3576, 600)
    m2.tiene_bateria = True
    m2.bateria_entregada = False
    m2.presionar_salto()
    for _ in range(30):
        m2.actualizar(DT, 1, True)
    comprobar(m2.tabiques[0].roto, "con batería el tabique se rompe desde abajo")
    comprobar(m2.jugador.rect.bottom <= 500, "Neli cabe por el hueco y pisa la pasarela")
    comprobar(m2.ruta_secreta, "se registra la ruta secreta")

    for _ in range(1500):
        direccion = 1
        if m2.jugador.rect.centerx >= 5120:
            direccion = -1
        m2.actualizar(DT, direccion, False)
        if m2.estado != "jugando":
            break
    comprobar(m2.estado == "completado", f"pasarela termina en la puerta (estado {m2.estado})")
    comprobar(m2.engranes_recogidos >= 3,
              f"recoge al menos 3 engranes de la pasarela ({m2.engranes_recogidos})")
    comprobar(m2.tiempo_final > 0, "la puerta de la pasarela completa 1-2")
    return m2


# ---------------------------------------------------------------------------
# Robot compactador y carcasa
# ---------------------------------------------------------------------------

def probar_carcasa():
    print("Robot compactador y carcasa")
    m = mundo()
    r = m.enemigos[1]

    m.jugador.colocar(r.rect.centerx, r.rect.top - 2)
    for _ in range(12):
        m.actualizar(DT, 0, False)
        if r.estado == "retraido":
            break
    comprobar(r.estado == "retraido", "el pisotón retrae al robot")

    m.jugador.colocar(2100, 1200)
    for _ in range(3):
        m.actualizar(DT, 0, False)
    comprobar(r.contacto_liberado, "al separarse se habilita un contacto nuevo")

    m.jugador.colocar(r.rect.centerx - 30, r.pie_y)
    for _ in range(4):
        m.actualizar(DT, 0, False)
        if r.estado == "lanzado":
            break
    comprobar(r.estado == "lanzado", "el contacto nuevo lanza la carcasa")

    for _ in range(240):
        m.actualizar(DT, 0, False)
        if r.rebotes >= 1:
            break
    comprobar(r.rebotes >= 1, "la carcasa rebota en la pared visible")
    comprobar(r.estado in ("lanzado", "retraido"), "la carcasa permanece en el mundo")


# ---------------------------------------------------------------------------
# Banderín, respawn y cámara vertical
# ---------------------------------------------------------------------------

def probar_banderin_y_camara():
    print("Banderín, respawn y cámara vertical")
    m = mundo()
    m.jugador.colocar(2200, 600)
    m.actualizar(DT, 0, False)
    comprobar(m.banderines[0].activo, "el banderín superior se activa")

    m.jugador.colocar(3600, 600)
    m.actualizar(DT, 0, False)
    m.recibir_dano("prueba")
    comprobar(2240 <= m.jugador.rect.centerx <= 2260,
              "el impacto normal reaparece en el banderín")
    comprobar(m.cam_snap or abs(m.cam_x - (m.jugador.rect.centerx - 480)) < 2,
              "la cámara hace snap al reaparecer")

    m.jugador.colocar(2200, 600)
    for _ in range(60):
        m.actualizar(DT, 1, False)
    y_alto = m.cam_y
    comprobar(y_alto <= 1160, "la cámara sube con Neli hasta el punto más alto")
    comprobar(0 <= m.jugador.rect.top - m.cam_y <= 540,
              "Neli sigue visible en el punto más alto")

    m.jugador.colocar(4800, 1200)
    for _ in range(90):
        m.actualizar(DT, 1, False)
    comprobar(m.cam_y > y_alto, "la cámara baja durante el descenso")
    comprobar(0 <= m.jugador.rect.top - m.cam_y <= 540,
              "Neli sigue visible durante el descenso")
    siguiente_toldo = 1320
    comprobar(0 <= siguiente_toldo - m.cam_y <= 540,
              "el siguiente toldo entra en pantalla")

    m.jugador.colocar(2200, 600)
    for _ in range(30):
        m.actualizar(DT, 1, False)
    m.presionar_salto()
    valores = [m.cam_y]
    for _ in range(70):
        m.actualizar(DT, 0, False)
        valores.append(m.cam_y)
    cambios = [b - a for a, b in zip(valores, valores[1:])]
    comprobar(all(c >= 0 for c in cambios) or all(c <= 0 for c in cambios),
              "un salto pequeño no hace oscilar la cámara")


# ---------------------------------------------------------------------------
# Resultado y transición 1-1 -> 1-2 -> 1-3
# ---------------------------------------------------------------------------

def _tecla(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


def probar_resultado_y_transicion():
    print("Resultado de 1-2 y transición 1-1 -> 1-2 -> 1-3")
    j = juego.Juego(nivel_inicial=0, perfil_temporal=True)
    try:
        comprobar(isinstance(j.escena, escenas.Partida1_1), "abre el 1-1 real")
        j.escena.mundo.estado = "fin"
        j.escena.mundo.tiempo_final = 20.0
        j.escena.actualizar(DT)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel), "el 1-1 pasa al resultado")
        j.escena.manejar_evento(_tecla(pygame.K_RETURN))
        comprobar(isinstance(j.escena, escenas.PartidaNivel) and j.escena.indice == 1,
                  "continuar desde 1-1 abre el 1-2 real")
        j.escena.dibujar(j.lienzo)
        comprobar(True, "el 1-2 se dibuja sin errores de color")

        m = j.escena.mundo
        m.estado = "completado"
        m.tiempo_final = 40.0
        m.ruta_secreta = True
        m.engranes_recogidos = 3
        j.escena.actualizar(DT)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel), "el 1-2 pasa al resultado")
        comprobar(j.escena.datos["ruta"] == "PASARELA", "el resultado indica PASARELA")
        comprobar(j.escena.datos["engranes"] == 3, "el resultado muestra 3 engranes")
        comprobar(j.escena.datos["engranes_total"] == 5, "el resultado muestra el total 5")
        j.escena.manejar_evento(_tecla(pygame.K_RETURN))
        comprobar(isinstance(j.escena, escenas.PartidaNivel) and j.escena.indice == 2,
                  "continuar desde 1-2 abre el 1-3 real")
        comprobar(j.perfil_temporal is not None, "se usó un perfil temporal")
        comprobar(all(str(j.perfil_temporal) in str(r) for r in j.guardado.rutas),
                  "el guardado temporal está fuera del perfil real")
    finally:
        temporal = j.perfil_temporal
        pygame.quit()
        if temporal is not None:
            shutil.rmtree(temporal, ignore_errors=True)


# ---------------------------------------------------------------------------
# Comando directo y menú normal
# ---------------------------------------------------------------------------

def probar_comando_directo():
    print("Comando --probar-nivel y menú normal")
    original = juego.Juego
    llamadas = []

    class FalsoJuego:
        def __init__(self, *args, **kwargs):
            llamadas.append((args, kwargs))

        def bucle(self):
            pass

    juego.Juego = FalsoJuego
    argv = sys.argv
    try:
        sys.argv = ["juego.py", "--probar-nivel", "1-2"]
        juego.main()
        comprobar(llamadas and llamadas[-1][1].get("nivel_inicial") == 1,
                  "--probar-nivel 1-2 abre el índice real 1-2")
        comprobar(llamadas and llamadas[-1][1].get("perfil_temporal") is True,
                  "--probar-nivel usa perfil temporal")
        llamadas.clear()
        sys.argv = ["juego.py"]
        juego.main()
        comprobar(llamadas and llamadas[-1][1] == {},
                  "sin argumentos abre el menú con el guardado real")
    finally:
        juego.Juego = original
        sys.argv = argv


def main():
    print(f"Perfil temporal: {BASE_TEMPORAL}")
    try:
        probar_ruta_inferior()
        probar_bateria_y_tabique()
        probar_carcasa()
        probar_banderin_y_camara()
        probar_resultado_y_transicion()
        probar_comando_directo()
    finally:
        pygame.quit()
        shutil.rmtree(BASE_TEMPORAL, ignore_errors=True)

    print()
    if FALLOS:
        print(f"FALLOS: {len(FALLOS)}")
        for fallo in FALLOS:
            print(f"  - {fallo}")
        return 1
    print("PRUEBAS 1-2: TODO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

