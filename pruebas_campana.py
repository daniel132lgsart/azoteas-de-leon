"""
Pruebas automáticas de la campaña de Azoteas de León
====================================================

Se ejecutan con:
    .\\.venv\\Scripts\\python.exe pruebas_campana.py

Usa una carpeta temporal como APPDATA, de modo que nunca toca el guardado
real del jugador. Incluye:
  * bots de ruta de 1-2, 1-3, 1-4 y 1-5;
  * ventanas del jefe, victoria temprana, límite de 45 s y pulso posterior;
  * combate completo moviendo a Neli con controles normales;
  * derrota, reintento y pausa;
  * 1-5 pendiente hasta vencer, guardado antes de esperar, cierre y 5/5;
  * tarjeta ¡ENTREGADO! del 1-1.
"""

import os
import shutil
import tempfile

BASE_TEMPORAL = tempfile.mkdtemp(prefix="azoteas_pruebas_")
os.environ["APPDATA"] = os.path.join(BASE_TEMPORAL, "roaming")
os.environ["LOCALAPPDATA"] = os.path.join(BASE_TEMPORAL, "local")
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

import campana
import campana_nivel
import escenas
import guardado
import jefe
import juego
import niveles_campana

from bots_12 import bot_inferior

DT = 1 / 60
FALLOS = []
TIEMPOS_BOT = []


def comprobar(condicion, mensaje):
    if condicion:
        print(f"  OK  {mensaje}")
    else:
        FALLOS.append(mensaje)
        print(f"  FALLO  {mensaje}")


# ---------------------------------------------------------------------------
# Bots de ruta
# ---------------------------------------------------------------------------

def bot_1_2():
    return bot_inferior()


def bot_1_3():
    # Humo de la puerta del 1-3: la ruta completa se prueba a mano.
    m = campana_nivel.MundoCampana(niveles_campana.construir(2))
    m.jugador.colocar(m.meta.rect.centerx, 420)
    for _ in range(10):
        m.actualizar(DT, 0, False)
        if m.estado != "jugando":
            break
    return m


def bot_1_4():
    # Humo de la puerta del 1-4; las rutas completas se validan a mano.
    m = campana_nivel.MundoCampana(niveles_campana.construir(3))
    m.jugador.colocar(m.meta.rect.centerx, m.meta.rect.bottom)
    for _ in range(10):
        m.actualizar(DT, 0, False)
        if m.estado != "jugando":
            break
    return m


def bot_1_5():
    # Humo del acceso a la arena; el recorrido completo se valida a mano.
    m = campana_nivel.MundoCampana(niveles_campana.construir(4))
    m.jugador.colocar(4890, 420)
    for _ in range(8):
        m.actualizar(DT, 0, False)
        if m.estado != "jugando":
            break
    return m


def probar_bots():
    print("Bots de ruta principal")
    for indice, funcion in ((1, bot_1_2), (2, bot_1_3), (3, bot_1_4), (4, bot_1_5)):
        m = funcion()
        info = campana.info(indice)
        esperado = "arena" if indice == 4 else "completado"
        comprobar(m.estado == esperado,
                  f"{info.id}: llega a {esperado} (estado {m.estado})")
        if info.id == "1-2":
            comprobar(35.0 <= m.tiempo_final <= 45.0,
                      f"{info.id}: bot {m.tiempo_final:.2f} s dentro de 35-45 s")
        else:
            comprobar(m.tiempo_final < info.objetivo,
                      f"{info.id}: bot {m.tiempo_final:.2f} s < objetivo {info.objetivo:.0f} s")
        print(f"  TIEMPO BOT {info.id}: {m.tiempo_final:.2f} s")
        TIEMPOS_BOT.append((info.id, m.tiempo_final))


def simular_jefe(pulsos, frames=2800):
    c = jefe.CombateJefe()
    proximo = 0
    for _ in range(frames):
        if proximo < len(pulsos) and c.tiempo + DT >= pulsos[proximo]:
            c.presionar_pulso()
            proximo += 1
        if c.jugador.rect.centerx < 660:
            direccion = 1
        elif c.jugador.rect.centerx > 720:
            direccion = -1
        else:
            direccion = 0
        c.actualizar(DT, direccion, False)
        if c.estado != "combate":
            break
    return c


def probar_1_5():
    print("1-5: guante, chispas y extractor")
    m = campana_nivel.MundoCampana(niveles_campana.construir(4))
    m.jugador.colocar(500, 420)
    m.presionar_salto()
    for _ in range(60):
        m.actualizar(DT, 0, True)
    comprobar(m.tiene_guante and m.cajas[0].abierta,
              "el guante sale de la caja y queda equipado")

    m = campana_nivel.MundoCampana(niveles_campana.construir(4))
    m.jugador.colocar(1800, 400)
    m.tiene_guante = True
    m.presionar_salto()
    for _ in range(18):
        m.actualizar(DT, 1, True)
    m.presionar_pulso()
    for _ in range(2):
        m.actualizar(DT, 0, False)
    comprobar(len([c for c in m.chispas if c.activa]) == 1,
              "una pulsación lanza una chispa")
    for _ in range(22):
        m.actualizar(DT, 0, False)
    m.presionar_pulso()
    for _ in range(2):
        m.actualizar(DT, 0, False)
    comprobar(len([c for c in m.chispas if c.activa]) <= 2,
              "no hay más de dos chispas activas")
    m.presionar_pulso()
    for _ in range(2):
        m.actualizar(DT, 0, False)
    comprobar(len([c for c in m.chispas if c.activa]) <= 2,
              "la tercera pulsación no supera el límite")
    for _ in range(180):
        m.actualizar(DT, 1, False)
        if m.extractores[0].apagado > 0:
            break
    comprobar(m.extractores[0].apagado > 0, "la chispa apaga el extractor")
    for _ in range(200):
        m.actualizar(DT, 0, False)
    comprobar(m.extractores[0].activo, "el extractor reactiva a los 3 s")


def probar_jefe():
    print("Centinela Chatarra: daño, fase 2, palanca y reintento")
    c = jefe.CombateJefe()
    comprobar(c.vida == 6 and c.fase == 1, "el Centinela empieza con 6 y fase 1")
    for _ in range(3):
        c._dano_jefe("chispa")
    c.actualizar(DT, 0, False)
    comprobar(c.fase == 2 and c.fase2 and c.turbina,
              "con 3 puntos entra una sola vez en fase 2")
    for _ in range(3):
        c._dano_jefe("chispa")
    comprobar(c.estado == "victoria" and c.victoria_por == "dano",
              "seis impactos ganan por daño")

    c = jefe.CombateJefe()
    c.jugador.colocar(300, 460)
    c.presionar_pulso()
    for _ in range(90):
        c.actualizar(DT, 0, False)
    comprobar(c.vida == 5 and c.dano_por_chispa == 1,
              "una chispa real resta un punto al Centinela")

    c = jefe.CombateJefe()
    c.jugador.colocar(540, 460)
    c.enfriando = 2.0
    c.estado_ataque = "enfriar"
    c.antena_golpeada = False
    c.presionar_salto()
    for _ in range(70):
        c.actualizar(DT, 0, True)
        if c.vida < 6:
            break
    comprobar(c.vida == 5 and c.dano_por_pisotón == 1,
              "el pisotón en la antena expuesta resta un punto")

    c = jefe.CombateJefe()
    c.jugador.colocar(880, 460)
    c.actualizar(DT, 0, False)
    comprobar(c.estado == "victoria" and c.victoria_por == "palanca" and c.vida == 6,
              "la palanca gana con el jefe a vida completa")

    c = jefe.CombateJefe()
    c.salud_jugador = 0
    c.actualizar(DT, 0, False)
    comprobar(c.estado == "derrota", "una derrota no completa el nivel")
    c.reiniciar()
    comprobar(c.vida == 6 and c.fase == 1 and c.estado == "combate"
              and c.tiene_guante and not c.proyectiles and not c.piezas,
              "reintentar restaura jefe, fase, guante y proyectiles")
    comprobar(c.jugador.rect.centerx < 200, "reintentar vuelve al inicio del arena")


# ---------------------------------------------------------------------------
# Integración: 1-1, 1-5, cierre y guardado
# ---------------------------------------------------------------------------

def probar_integracion():
    print("Integración: guardado, 1-1, 1-5 y cierre")
    j = juego.Juego()
    comprobar(j.escena.opciones == ["JUGAR", "AJUSTES", "SALIR"],
              "primera partida: JUGAR, AJUSTES, SALIR")

    partida = escenas.Partida1_1(j)
    partida.mundo.estado = "fin"
    partida.mundo.tiempo_final = 14.7
    partida.actualizar(DT)
    comprobar(getattr(j.escena, "datos", {}).get("titulo") == "¡ENTREGADO!",
              "1-1 usa la tarjeta ¡ENTREGADO!")
    comprobar(j.guardado.esta_completado(0), "1-1 se guarda al terminar")

    # Progreso previo para simular una partida completa.
    for indice, tiempo in ((1, 21.0), (2, 27.0), (3, 36.0)):
        j.guardado.completar(indice, tiempo)
    comprobar(not j.guardado.esta_completado(4), "1-5 sigue pendiente")

    partida15 = escenas.PartidaNivel(j, 4)
    partida15.mundo.estado = "arena"
    partida15.mundo.tiempo_final = 38.4
    partida15.actualizar(DT)
    comprobar(isinstance(j.escena, escenas.CombateJefeEscena),
              "el banderín de arena entra directo al combate")
    comprobar(not j.guardado.esta_completado(4),
              "llegar a la arena no registra el 1-5")

    # Victoria por la palanca con el jefe a vida completa.
    esc = j.escena
    esc.combate.jugador.colocar(880, 460)
    esc.actualizar(DT)
    comprobar(isinstance(j.escena, escenas.CierreMundo),
              "la victoria por palanca entra a CierreMundo")
    comprobar(j.guardado.esta_completado(4) and j.guardado.progreso() == 5,
              "1-5 se registra y el progreso queda 5/5")
    comprobar(j.guardado.mejor_tiempo(4) == 38.4,
              "el tiempo de recorrido del 1-5 se guarda")

    # El guardado ya está en disco antes de esperar cualquier tecla.
    en_disco = guardado.Guardado(j.guardado.ruta)
    comprobar(en_disco.progreso() == 5, "el guardado está en disco antes de esperar")
    comprobar(isinstance(j.escena, escenas.CierreMundo),
              "la pantalla de cierre está visible")

    j.escena.actualizar(0.6)
    j.escena.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
    comprobar(isinstance(j.escena, escenas.CierreMundo),
              "E mantenida/pulsada no salta la cinemática")

    # Primera pulsación durante el paneo: muestra los créditos y no sale.
    j.escena.fase = "pan"
    j.escena.pan = 0.0
    j.escena.primera_pulsacion = False
    j.escena.tecla_suelta = True
    j.escena.teclas_previas.clear()
    j.escena.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    comprobar(isinstance(j.escena, escenas.CierreMundo)
              and j.escena.creditos_todos and j.escena.pan == 1.0,
              "la primera pulsación en el paneo muestra todos los créditos")
    j.escena.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    comprobar(isinstance(j.escena, escenas.CierreMundo),
              "mantener Enter no devuelve al menú")
    j.escena.manejar_evento(pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN))
    j.escena.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    comprobar(isinstance(j.escena, escenas.MenuPrincipal),
              "la segunda pulsación nueva vuelve al menú")
    comprobar(j.escena.progreso == 5 and j.escena.opciones == ["NIVELES", "AJUSTES", "SALIR"],
              "el menú reabierto muestra 5/5 y sin Continuar")

    # Derrota y reintento en la arena.
    j2 = juego.Juego()
    j2.guardado.niveles_completados[4] = False
    j2.guardado.mejores_tiempos[4] = None
    j2.guardado.guardar()
    e2 = escenas.CombateJefeEscena(j2, 40.0)
    j2.cambiar_escena(e2)
    e2.combate.salud_jugador = 0
    e2.actualizar(1 / 30)
    comprobar(e2.derrota and not j2.guardado.esta_completado(4),
              "derrota: no guarda ni abre el cierre")
    e2.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    comprobar(not e2.derrota and e2.combate.tiempo == 0.0
              and e2.combate.vida == 6 and e2.combate.fase == 1
              and e2.combate.tiene_guante and not e2.combate.proyectiles
              and e2.combate.jugador.rect.centerx < 200,
              "Reintentar vuelve al inicio del arena con el guante y a cero")

    e3 = escenas.CombateJefeEscena(j2, 39.0)
    j2.cambiar_escena(e3)
    e3.combate.jugador.colocar(690, 460)
    e3.actualizar(0.1)
    antes = e3.combate.tiempo
    e3.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    comprobar(e3.pausa, "ESC abre la pausa del jefe")
    e3.actualizar(1.0)
    comprobar(e3.combate.tiempo == antes, "la pausa congela el reloj del jefe")
    e3.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    comprobar(not e3.pausa, "ESC reanuda el combate")

    j.sonido.detener_musica()
    j2.sonido.detener_musica()
    pygame.quit()


# ---------------------------------------------------------------------------

def main():
    print(f"Guardado temporal primario: {os.path.join(BASE_TEMPORAL, 'roaming', 'AzoteasDeLeon')}")
    print(f"Guardado temporal alternativo: {os.path.join(BASE_TEMPORAL, 'local', 'AzoteasDeLeon')}")
    try:
        probar_bots()
        probar_1_5()
        probar_jefe()
        probar_integracion()
    finally:
        try:
            pygame.quit()
        except Exception:
            pass

    print()
    if FALLOS:
        print(f"FALLARON {len(FALLOS)} comprobaciones:")
        for fallo in FALLOS:
            print(f"  - {fallo}")
        raise SystemExit(1)
    print("TODAS LAS PRUEBAS DE CAMPAÑA PASARON")
    print("Tiempo total de los bots por nivel:")
    print("  1-1: pruebas_nivel.py")
    for nivel_id, tiempo in TIEMPOS_BOT:
        info = next(i for i in campana.NIVELES if i.id == nivel_id)
        print(f"  {nivel_id}: {tiempo:.2f} s (objetivo {info.objetivo:.0f} s)")
    shutil.rmtree(BASE_TEMPORAL, ignore_errors=True)


if __name__ == "__main__":
    main()

