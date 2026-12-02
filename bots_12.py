"""Bots de ruta del nivel 1-2, usados por las pruebas.

Usan exclusivamente los controles reales (dirección y salto) sobre
MundoCampana. No colocan a Neli ni modifican el mundo a mitad del recorrido.
"""

import campana_nivel
import niveles_campana

DT = 1 / 60


def _mundo():
    return campana_nivel.MundoCampana(niveles_campana.construir(1))


def correr(secreto=False, max_frames=9000):
    m = _mundo()
    m.hitos = {"entrada": 0.0}
    e1, e2, e3 = m.moviles
    dron, r1, r2 = m.enemigos[0], m.enemigos[1], m.enemigos[2]
    estado = "entrada"
    salto = 0

    for frame in range(max_frames):
        estado_previo = estado
        direccion = 0
        if estado == "entrada":
            direccion = 1
            if not secreto:
                if m.jugador.en_piso and 600 <= m.jugador.rect.centerx <= 660 and salto == 0:
                    m.presionar_salto()
                    salto = 24
                if m.jugador.rect.centerx >= 1760:
                    estado = "e1_espera"
            else:
                if not m.cajas[0].abierta:
                    if m.jugador.rect.centerx < 535:
                        direccion = 1
                    else:
                        direccion = 0
                    if (m.jugador.en_piso and 520 <= m.jugador.rect.centerx <= 570
                            and abs(m.jugador.vel_x) < 25 and salto == 0):
                        m.presionar_salto()
                        salto = 24
                else:
                    if m.jugador.en_piso and 630 <= m.jugador.rect.centerx <= 690 and salto == 0:
                        m.presionar_salto()
                        salto = 24
                    if m.jugador.rect.centerx >= 1760:
                        estado = "e1_espera"

        elif estado == "e1_espera":
            if m._soporte_movil() is e1:
                estado = "e1_viaje"

        elif estado == "e1_viaje":
            if m.jugador.rect.centerx < 1875:
                direccion = 1
            if e1.rect.top <= 1205 and m.jugador.rect.centerx < 1940:
                direccion = 1
            if m.jugador.rect.centerx > 1935 and m.jugador.rect.bottom <= 1201:
                estado = "l1"

        elif estado == "l1":
            direccion = 1
            if r1.estado == "activo" and m.jugador.en_piso and salto == 0:
                if r1.rect.left - 100 <= m.jugador.rect.centerx <= r1.rect.left - 35:
                    m.presionar_salto()
                    salto = 24
            if m.jugador.rect.centerx >= 2610:
                estado = "e2_espera"

        elif estado == "e2_espera":
            if m.jugador.rect.centerx < 2615:
                direccion = 1
            if m._soporte_movil() is e2:
                estado = "e2_viaje"

        elif estado == "e2_viaje":
            if m.jugador.rect.centerx < 2720:
                direccion = 1
            if e2.rect.top <= 905 and m.jugador.rect.centerx < 2750:
                direccion = 1
            if m.jugador.rect.centerx > 2650 and m.jugador.rect.bottom <= 901:
                estado = "l2"

        elif estado == "l2":
            soporte = m._soporte_movil()
            if soporte is e2 and m.jugador.en_piso and salto == 0:
                m.presionar_salto()
                salto = 18
            elif m.jugador.en_piso:
                direccion = -1
                if r2.estado == "activo" and salto == 0:
                    if r2.rect.right + 35 <= m.jugador.rect.centerx <= r2.rect.right + 110:
                        m.presionar_salto()
                        salto = 24
            else:
                if r2.estado == "retraido" and m.jugador.rect.centerx > 2350:
                    direccion = 1
                else:
                    direccion = -1
            if m.jugador.rect.centerx <= 1950:
                estado = "e3_espera"

        elif estado == "e3_espera":
            if m.jugador.rect.centerx > 1950:
                direccion = -1
            if m._soporte_movil() is e3:
                estado = "e3_viaje"

        elif estado == "e3_viaje":
            if e3.rect.top <= 602 and m.jugador.en_piso:
                direccion = 1
                if salto == 0:
                    m.presionar_salto()
                    salto = 18
                if m.jugador.rect.centerx > 1900 and m.jugador.rect.bottom <= 601:
                    estado = "l3"

        elif estado == "l3":
            direccion = 1
            if m.jugador.rect.centerx >= 2220:
                estado = "pasillo"

        elif estado == "pasillo":
            direccion = 1
            for ducto in m.ductos:
                if (m.jugador.rect.centerx < ducto.rect.left - 5
                        and ducto.rect.left - m.jugador.rect.centerx < 155
                        and ducto.rect.right > m.jugador.rect.centerx
                        and ducto.fase() != "calma"):
                    direccion = 0
                    break
            if secreto and m.tiene_bateria and m.jugador.rect.centerx >= 3576:
                direccion = 0
                if salto == 0:
                    m.presionar_salto()
                    salto = 24
                if m.jugador.rect.bottom <= 505 and m.jugador.rect.centerx > 3576:
                    estado = "pasarela"
            elif not secreto and m.jugador.rect.centerx >= 4460:
                estado = "descenso"

        elif estado == "pasarela":
            direccion = 1
            if m.jugador.rect.centerx >= 4400:
                estado = "descenso"

        elif estado == "descenso":
            direccion = 1
            if m.jugador.rect.centerx >= 5120:
                direccion = -1
            if m.jugador.rect.bottom >= 1440:
                estado = "puerta"

        elif estado == "puerta":
            if m.jugador.rect.centerx > 5160:
                direccion = -1
            elif m.jugador.rect.centerx < 5140:
                direccion = 1

        m.actualizar(DT, direccion, salto > 0)
        if salto > 0:
            salto -= 1
        if estado != estado_previo:
            m.hitos[estado] = m.tiempo
        if m.estado != "jugando":
            return m
    return m


def bot_inferior():
    return correr(secreto=False)


def bot_secreto():
    return correr(secreto=True)

