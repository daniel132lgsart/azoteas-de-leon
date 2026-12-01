r"""
Pruebas automáticas de Azoteas de León
======================================

No abre ventana: simula el nivel con el mismo movimiento del juego.
Sirve para comprobar que las dos rutas se pueden terminar, que el
banderín devuelve al punto de control, que el toldo de rescate rebota,
que los 6 engranes se pueden recoger y que una partida nueva empieza
en cero.

Ejecutar:
    .\.venv\Scripts\python.exe pruebas_nivel.py
"""

import nivel

DT = 1.0 / 60.0


class Piloto:
    """Pequeño piloto automático: corre a la derecha y salta en ciertos puntos."""

    def __init__(self, saltos):
        self.saltos = list(saltos)
        self.sosteniendo = 0

    def paso(self, mundo):
        jugador = mundo.jugador
        if (mundo.estado == "jugando" and self.sosteniendo == 0
                and jugador.en_piso and self.saltos):
            x, mantener = self.saltos[0]
            if jugador.rect.centerx >= x:
                mundo.presionar_salto()
                self.sosteniendo = mantener
                self.saltos.pop(0)
        apretado = self.sosteniendo > 0
        if self.sosteniendo > 0:
            self.sosteniendo -= 1
        return 1, apretado


def completar(saltos, mundo=None, limite=5000):
    if mundo is None:
        mundo = nivel.Mundo()
    piloto = Piloto(saltos)
    for _ in range(limite):
        direccion, apretado = piloto.paso(mundo)
        mundo.actualizar(DT, direccion, apretado)
        if mundo.estado == "fin":
            return mundo, True
    return mundo, False


SALTOS_BAJA = [
    (390, 22), (850, 22), (1810, 22), (2290, 22), (3235, 22), (4010, 22),
]
SALTOS_ALTA = [
    (390, 22), (850, 22), (1810, 22),
    (2290, 2), (2410, 22), (2720, 22), (3040, 22), (3340, 22), (3640, 22), (3940, 22),
]


def prueba_rutas():
    m, ok = completar(SALTOS_BAJA)
    assert ok, "la ruta de la pasarela no llegó al letrero"
    assert m.engranes_recogidos == 0, "la ruta baja recogió engranes sin querer"
    assert m.etiqueta_ruta() == "PASARELA", f"ruta inesperada: {m.etiqueta_ruta()}"
    assert m.letras_encendidas == 4, "el letrero no terminó de encenderse"
    assert m.focos_encendidos == 0, "con 0 engranes no debe haber focos extra"
    print(f"Ruta pasarela: OK · 0 engranes · {m.tiempo_final:.1f} s")

    m, ok = completar(SALTOS_ALTA)
    assert ok, "la ruta de los toldos no llegó al letrero"
    assert m.etiqueta_ruta() == "TOLDOS", f"ruta inesperada: {m.etiqueta_ruta()}"
    assert m.letras_encendidas == 4, "el letrero no terminó de encenderse"
    print(f"Ruta toldos: OK · {m.engranes_recogidos} engranes · {m.tiempo_final:.1f} s")


def prueba_banderin():
    m = nivel.Mundo()
    piloto = Piloto([(390, 22), (850, 22)])  # llega al banderín, pero no salta el hueco 2
    tiempo_banderin = None
    reaparecio = False
    for _ in range(3000):
        direccion, apretado = piloto.paso(m)
        m.actualizar(DT, direccion, apretado)
        if m.banderin.activo and tiempo_banderin is None:
            tiempo_banderin = m.tiempo
        if "reaparecer" in m.eventos():
            reaparecio = True
            break
    assert m.banderin.activo, "el banderín no se activó al pasar"
    assert reaparecio, "Neli no reapareció después de caer al segundo hueco"
    assert 1700 <= m.jugador.rect.centerx <= 1740, f"reapareció en x={m.jugador.rect.centerx}"
    assert abs(m.jugador.rect.bottom - nivel.TECHO_INICIO) <= 1, "reapareció fuera del techo"
    assert m.tiempo > tiempo_banderin, "el tiempo se reinició al reaparecer"
    assert m.engranes_recogidos == 0

    # Ahora reintenta el segundo hueco y termina por la pasarela.
    m2, ok = completar([(1810, 22), (2290, 22), (3235, 22), (4010, 22)], mundo=m)
    assert ok, "no pudo terminar después de reaparecer en el banderín"
    print("Banderín: OK · reaparece antes del segundo hueco y permite terminar")


def prueba_reinicio():
    m, ok = completar(SALTOS_BAJA)
    assert ok
    # Esto es lo que hace el juego al pulsar R en la pantalla final.
    nueva = nivel.Mundo()
    assert nueva.tiempo == 0.0, "la partida nueva no empieza en tiempo 0"
    assert nueva.engranes_recogidos == 0, "la partida nueva no empieza sin engranes"
    assert not nueva.banderin.activo, "el banderín de la partida nueva ya está activo"
    assert nueva.jugador.rect.x == nivel.X_INICIO, "Neli no empieza en el taller"
    for _ in range(60):
        nueva.actualizar(DT, 0, False)
    assert nueva.tiempo > 0.9, "el tiempo no corre en la partida nueva"
    print("Partida nueva: OK · tiempo y engranes vuelven a cero")


def prueba_engranes():
    m = nivel.Mundo()
    alturas = [330, 330, 300, 320, 320, 290]
    for engrane, altura in zip(m.engranes, alturas):
        m.jugador.colocar(engrane.x, altura)
        m.presionar_salto()
        for _ in range(80):
            m.actualizar(DT, 0, True)
        assert engrane.recogido, f"no se pudo recoger el engrane en x={engrane.x}"
    assert m.engranes_recogidos == nivel.ENGENES_TOTAL == 6, "no se recogieron los 6 engranes"
    print("Engranes: OK · los 6 se pueden recoger")


def prueba_rescate():
    m = nivel.Mundo()
    m.jugador.colocar(840, nivel.TECHO_INICIO)
    reboto = False
    for _ in range(240):
        m.actualizar(DT, 1, False)
        if "resorte" in m.eventos():
            reboto = True
            break
    assert reboto, "el toldo de rescate no rebotó"
    for _ in range(120):
        m.actualizar(DT, 1, True)
    assert m.jugador.rect.bottom <= nivel.TECHO_INICIO + 1, "tras rebotar no volvió a un techo"
    print("Toldo de rescate: OK · rebota y permite seguir")


def prueba_caida_toldos():
    m = nivel.Mundo()
    m.jugador.colocar(2960, 300)
    m.presionar_salto()
    for _ in range(80):
        m.actualizar(DT, 0, True)
    assert m.engranes_recogidos >= 1, "no se recogió el engrane de prueba"

    m.jugador.colocar(2880, 300)
    cayo = False
    for _ in range(300):
        m.actualizar(DT, 1, False)
        if m.jugador.en_piso and abs(m.jugador.rect.bottom - nivel.PASARELA_Y) <= 1:
            cayo = True
            break
    assert cayo, "al caer de un toldo no aterrizó en la pasarela"
    assert m.engranes_recogidos >= 1, "los engranes se perdieron al caer"
    assert m.estado == "jugando", "la caída reinició la partida"
    assert m.etiqueta_ruta() == "MIXTA", f"ruta inesperada tras caer: {m.etiqueta_ruta()}"
    print("Caída de toldos: OK · cae en la pasarela y conserva los engranes")


def prueba_letrero_con_todos():
    m = nivel.Mundo()
    alturas = [330, 330, 300, 320, 320, 290]
    for engrane, altura in zip(m.engranes, alturas):
        m.jugador.colocar(engrane.x, altura)
        m.presionar_salto()
        for _ in range(80):
            m.actualizar(DT, 0, True)
    assert m.engranes_recogidos == 6
    m.jugador.colocar(4200, nivel.TERRAZA_Y)
    for _ in range(300):
        m.actualizar(DT, 0, False)
        if m.estado == "fin":
            break
    assert m.estado == "fin", "el letrero no terminó de encenderse"
    assert m.letras_encendidas == 4, "no se encendieron las cuatro letras"
    assert m.focos_encendidos == 6, f"solo se encendieron {m.focos_encendidos} focos de 6"
    print("Letrero con 6 engranes: OK · cuatro letras y seis focos extra")


def main():
    prueba_rutas()
    prueba_banderin()
    prueba_reinicio()
    prueba_engranes()
    prueba_rescate()
    prueba_caida_toldos()
    prueba_letrero_con_todos()
    print("\nTodas las pruebas pasaron.")


if __name__ == "__main__":
    main()
