"""
Sonido de Azoteas de León
=========================

Música y efectos generados en el código con ondas cuadradas, triángulos y
ruido. No se descarga ningún archivo de audio: todo es original.

Si la computadora no tiene salida de audio, el juego sigue funcionando en
silencio (AudioSilencioso).
"""

import array
import math
import random

import pygame

FRECUENCIA_MUESTREO = 22050
NOTAS = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5,
         "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def frecuencia(nombre):
    """Convierte 'A4' o 'C#5' en hertzios."""
    if nombre[1] == "#":
        nota, octava = nombre[0] + "#", int(nombre[2:])
    else:
        nota, octava = nombre[0], int(nombre[1:])
    midi = 12 * (octava + 1) + NOTAS[nota]
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def _onda(forma, fase, duty=0.5):
    fase = fase % 1.0
    if forma == "cuadrada":
        return 1.0 if fase < duty else -1.0
    if forma == "triangulo":
        return 4.0 * abs(fase - 0.5) - 1.0
    if forma == "sierra":
        return 2.0 * fase - 1.0
    return math.sin(2.0 * math.pi * fase)


def _agregar(pista, inicio_seg, nombre_nota, duracion, volumen,
             forma="cuadrada", duty=0.5, ataque=0.008, liberacion=0.05):
    inicio = int(inicio_seg * FRECUENCIA_MUESTREO)
    dur = int(duracion * FRECUENCIA_MUESTREO)
    if inicio >= len(pista):
        return
    dur = min(dur, len(pista) - inicio)
    if dur <= 1:
        return
    f = frecuencia(nombre_nota)
    ataque_m = max(1, int(ataque * FRECUENCIA_MUESTREO))
    liberacion_m = max(1, int(liberacion * FRECUENCIA_MUESTREO))
    for i in range(dur):
        if i < ataque_m:
            env = i / ataque_m
        elif i > dur - liberacion_m:
            env = max(0.0, (dur - i) / liberacion_m)
        else:
            env = 1.0
        pista[inicio + i] += _onda(forma, f * i / FRECUENCIA_MUESTREO, duty) * volumen * env


def _agregar_ruido(pista, inicio_seg, duracion, volumen, azar):
    inicio = int(inicio_seg * FRECUENCIA_MUESTREO)
    dur = int(duracion * FRECUENCIA_MUESTREO)
    if inicio >= len(pista):
        return
    dur = min(dur, len(pista) - inicio)
    for i in range(dur):
        env = max(0.0, 1.0 - i / max(1, dur))
        pista[inicio + i] += azar.uniform(-1.0, 1.0) * volumen * env


def _a_bytes(pista):
    maximo = max(1e-6, max(abs(v) for v in pista))
    escala = 0.92 / maximo if maximo > 0.92 else 1.0
    datos = array.array("h")
    for valor in pista:
        muestra = int(max(-1.0, min(1.0, valor * escala)) * 32766)
        datos.append(muestra)
    return datos.tobytes()


def _generar_musica():
    bpm = 100.0
    pulso = 60.0 / bpm
    octavo = pulso / 2.0
    compases = 4
    total = int(compases * 4 * pulso * FRECUENCIA_MUESTREO) + 1
    pista = [0.0] * total

    melodia = (
        "A4", "C5", "E5", "D5", "C5", "B4", "A4", "G4",
        "F4", "A4", "C5", "A4", "G4", "F4", "E4", "D4",
        "E4", "G4", "C5", "E5", "D5", "C5", "B4", "G4",
        "D4", "F4", "A4", "G4", "F4", "E4", "D4", "E4",
    )
    for i, nota in enumerate(melodia):
        _agregar(pista, i * octavo, nota, octavo * 0.92, 0.15,
                 "cuadrada", 0.25, 0.006, 0.05)

    bajos = ("A2", "F2", "C3", "G2")
    arpegios = (
        ("A3", "C4", "E4", "C4"),
        ("F3", "A3", "C4", "A3"),
        ("C3", "E3", "G3", "E3"),
        ("G2", "B2", "D3", "B2"),
    )
    for compas in range(compases):
        base = compas * 4 * pulso
        _agregar(pista, base, bajos[compas], pulso * 1.85, 0.22, "triangulo")
        _agregar(pista, base + 2 * pulso, bajos[compas], pulso * 1.85, 0.16, "triangulo")
        for i in range(8):
            nota = arpegios[compas][i % 4]
            _agregar(pista, base + i * octavo, nota, octavo * 0.65, 0.06,
                     "cuadrada", 0.125, 0.005, 0.04)

    azar = random.Random(4)
    for compas in range(compases):
        base = compas * 4 * pulso
        for beat in range(4):
            _agregar(pista, base + beat * pulso, "A1" if compas % 2 == 0 else "F1",
                     0.10, 0.20, "seno", 0.5, 0.003, 0.03)
        _agregar_ruido(pista, base + 1 * pulso, 0.08, 0.10, azar)
        _agregar_ruido(pista, base + 3 * pulso, 0.08, 0.10, azar)
        for i in range(8):
            _agregar_ruido(pista, base + i * octavo, 0.025, 0.035, azar)

    # Suaviza el inicio y el final para que el bucle no chasquee
    corte = int(0.006 * FRECUENCIA_MUESTREO)
    for i in range(corte):
        pista[i] *= i / corte
        pista[-1 - i] *= i / corte

    return pygame.mixer.Sound(buffer=_a_bytes(pista))


def _nuevo_buffer(duracion):
    return [0.0] * int(duracion * FRECUENCIA_MUESTREO)


def _sonido_salto():
    p = _nuevo_buffer(0.16)
    _agregar(p, 0.0, "A4", 0.05, 0.22, "cuadrada", 0.25)
    _agregar(p, 0.045, "E5", 0.09, 0.22, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_aterrizaje():
    p = _nuevo_buffer(0.12)
    _agregar(p, 0.0, "A2", 0.10, 0.30, "seno")
    _agregar_ruido(p, 0.0, 0.07, 0.18, random.Random(9))
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_resorte():
    p = _nuevo_buffer(0.30)
    _agregar(p, 0.0, "C4", 0.09, 0.20, "cuadrada", 0.5)
    _agregar(p, 0.07, "G4", 0.10, 0.20, "cuadrada", 0.5)
    _agregar(p, 0.15, "E5", 0.14, 0.20, "cuadrada", 0.5)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_paso():
    p = _nuevo_buffer(0.07)
    _agregar(p, 0.0, "A3", 0.035, 0.10, "triangulo", 0.5, 0.002, 0.02)
    _agregar_ruido(p, 0.0, 0.025, 0.045, random.Random(55))
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_engrane():
    p = _nuevo_buffer(0.22)
    _agregar(p, 0.0, "E6", 0.07, 0.20, "cuadrada", 0.25)
    _agregar(p, 0.07, "C7", 0.12, 0.18, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_banderin():
    p = _nuevo_buffer(0.45)
    for i, nota in enumerate(("C5", "E5", "G5")):
        _agregar(p, i * 0.11, nota, 0.22, 0.18, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_viento():
    p = _nuevo_buffer(0.60)
    _agregar_ruido(p, 0.0, 0.55, 0.16, random.Random(21))
    _agregar(p, 0.0, "D4", 0.50, 0.05, "sierra")
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_gato():
    p = _nuevo_buffer(0.34)
    _agregar(p, 0.0, "E4", 0.10, 0.16, "triangulo")
    _agregar(p, 0.08, "A4", 0.12, 0.16, "triangulo")
    _agregar(p, 0.17, "C5", 0.14, 0.14, "triangulo")
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_palomas():
    p = _nuevo_buffer(0.35)
    azar = random.Random(33)
    for inicio in (0.0, 0.08, 0.17, 0.25):
        _agregar_ruido(p, inicio, 0.06, 0.12, azar)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_reaparecer():
    p = _nuevo_buffer(0.40)
    _agregar(p, 0.0, "E5", 0.10, 0.16, "cuadrada", 0.5)
    _agregar(p, 0.10, "C5", 0.10, 0.16, "cuadrada", 0.5)
    _agregar(p, 0.20, "G4", 0.18, 0.16, "cuadrada", 0.5)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_enchufe():
    p = _nuevo_buffer(0.55)
    _agregar_ruido(p, 0.0, 0.12, 0.22, random.Random(44))
    _agregar(p, 0.02, "A2", 0.35, 0.20, "sierra")
    _agregar(p, 0.16, "E3", 0.30, 0.14, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_letra(indice):
    p = _nuevo_buffer(0.38)
    nota = ("C6", "E6", "G6", "C7")[indice % 4]
    _agregar(p, 0.0, nota, 0.30, 0.22, "cuadrada", 0.25)
    _agregar(p, 0.0, nota.replace("6", "5").replace("7", "6"), 0.30, 0.08, "seno")
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_foco():
    p = _nuevo_buffer(0.16)
    _agregar(p, 0.0, "G6", 0.08, 0.14, "cuadrada", 0.5)
    _agregar(p, 0.07, "C7", 0.08, 0.14, "cuadrada", 0.5)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_victoria():
    p = _nuevo_buffer(1.8)
    notas = (("C5", 0.0), ("E5", 0.13), ("G5", 0.26), ("C6", 0.39),
             ("G5", 0.55), ("C6", 0.70))
    for nota, inicio in notas:
        _agregar(p, inicio, nota, 0.30, 0.18, "cuadrada", 0.25)
    for nota in ("C4", "E4", "G4", "C5"):
        _agregar(p, 0.85, nota, 0.90, 0.09, "triangulo")
    return pygame.mixer.Sound(buffer=_a_bytes(p))



def _generar_musica_jefe():
    bpm = 132.0
    pulso = 60.0 / bpm
    octavo = pulso / 2.0
    compases = 4
    total = int(compases * 4 * pulso * FRECUENCIA_MUESTREO) + 1
    pista = [0.0] * total

    melodia = (
        "D5", "F5", "A5", "G5", "F5", "E5", "D5", "C5",
        "D5", "F5", "A5", "C6", "A5", "G5", "F5", "E5",
        "D5", "A4", "D5", "F5", "E5", "D5", "C5", "A4",
        "A#4", "D5", "F5", "E5", "D5", "C5", "A#4", "A4",
    )
    for i, nota in enumerate(melodia):
        _agregar(pista, i * octavo, nota, octavo * 0.86, 0.13,
                 "cuadrada", 0.25, 0.005, 0.04)

    bajos = ("D2", "D2", "A#2", "A2")
    for compas in range(compases):
        base = compas * 4 * pulso
        _agregar(pista, base, bajos[compas], pulso * 1.7, 0.22, "triangulo")
        _agregar(pista, base + 2 * pulso, bajos[compas], pulso * 1.7, 0.16, "triangulo")
        _agregar(pista, base, "D4", pulso * 3.7, 0.035, "sierra")

    azar = random.Random(17)
    for compas in range(compases):
        base = compas * 4 * pulso
        for beat in range(4):
            _agregar(pista, base + beat * pulso, "D1", 0.08, 0.20, "seno", 0.5, 0.002, 0.02)
        _agregar_ruido(pista, base + 1 * pulso, 0.06, 0.09, azar)
        _agregar_ruido(pista, base + 3 * pulso, 0.06, 0.09, azar)
        for i in range(8):
            _agregar_ruido(pista, base + i * octavo, 0.02, 0.03, azar)

    corte = int(0.006 * FRECUENCIA_MUESTREO)
    for i in range(corte):
        pista[i] *= i / corte
        pista[-1 - i] *= i / corte
    return pygame.mixer.Sound(buffer=_a_bytes(pista))


def _generar_fanfarria_cierre():
    """Fanfarria original de 8 bits, una sola vez, ~2,7 s."""
    p = _nuevo_buffer(2.75)
    # Llamada y respuesta de metales de consola.
    notas = (
        ("C5", 0.00, 0.16), ("E5", 0.17, 0.16), ("G5", 0.34, 0.16),
        ("C6", 0.51, 0.34), ("G5", 0.88, 0.14), ("C6", 1.04, 0.22),
        ("E6", 1.28, 0.30), ("D6", 1.60, 0.16), ("C6", 1.77, 0.42),
        ("G5", 2.20, 0.18), ("C6", 2.39, 0.34),
    )
    for nota, inicio, duracion in notas:
        _agregar(p, inicio, nota, duracion, 0.20, "cuadrada", 0.25, 0.005, 0.05)
        _agregar(p, inicio, nota, duracion, 0.10, "triangulo", 0.5, 0.005, 0.05)
    for nota, inicio in (("C3", 0.0), ("G2", 0.51), ("C3", 1.28), ("G2", 1.77), ("C3", 2.39)):
        _agregar(p, inicio, nota, 0.55, 0.16, "triangulo", 0.5, 0.006, 0.08)
    _agregar_ruido(p, 0.51, 0.06, 0.05, random.Random(22))
    _agregar_ruido(p, 2.39, 0.08, 0.05, random.Random(23))
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _generar_musica_creditos():
    """Melodía nostálgica de créditos, en bucle, sintetizada."""
    bpm = 76.0
    pulso = 60.0 / bpm
    octavo = pulso / 2.0
    compases = 8
    total = int(compases * 4 * pulso * FRECUENCIA_MUESTREO) + 1
    p = [0.0] * total
    # Progresión Am - F - C - G, luego Am - F - G - C.
    acordes = ("A2", "F2", "C3", "G2", "A2", "F2", "G2", "C3")
    arpegios = (
        ("A3", "C4", "E4", "C4"), ("F3", "A3", "C4", "A3"),
        ("C3", "E3", "G3", "E3"), ("G2", "B2", "D3", "B2"),
        ("A3", "C4", "E4", "C4"), ("F3", "A3", "C4", "A3"),
        ("G2", "B2", "D3", "B2"), ("C3", "E3", "G3", "E3"),
    )
    melodia = (
        "E5", "C5", "A4", "C5", "F5", "E5", "C5", "A4",
        "G4", "C5", "E5", "G5", "D5", "B4", "G4", "B4",
        "A4", "C5", "E5", "A5", "G5", "E5", "C5", "E5",
        "D5", "C5", "B4", "G4", "C5", "E5", "G5", "E5",
    )
    for compas in range(compases):
        base = compas * 4 * pulso
        _agregar(p, base, acordes[compas], pulso * 3.3, 0.14, "triangulo", 0.5, 0.01, 0.10)
        _agregar(p, base + 2 * pulso, acordes[compas], pulso * 1.7, 0.08, "seno", 0.5, 0.01, 0.08)
        for i in range(8):
            nota = arpegios[compas][i % 4]
            _agregar(p, base + i * octavo, nota, octavo * 0.75, 0.045,
                     "cuadrada", 0.125, 0.006, 0.05)
    for i, nota in enumerate(melodia):
        _agregar(p, i * (pulso / 2.0), nota, pulso * 0.46, 0.13,
                 "cuadrada", 0.25, 0.008, 0.06)
    # Percusión muy suave.
    azar = random.Random(77)
    for compas in range(compases):
        base = compas * 4 * pulso
        _agregar(p, base, "A1" if compas % 2 == 0 else "F1", 0.12, 0.12,
                 "seno", 0.5, 0.004, 0.05)
        _agregar_ruido(p, base + pulso, 0.04, 0.025, azar)
    corte = int(0.01 * FRECUENCIA_MUESTREO)
    for i in range(corte):
        p[i] *= i / corte
        p[-1 - i] *= i / corte
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_pulso():
    p = _nuevo_buffer(0.26)
    _agregar(p, 0.0, "A4", 0.06, 0.18, "cuadrada", 0.25)
    _agregar(p, 0.05, "E5", 0.08, 0.18, "cuadrada", 0.25)
    _agregar(p, 0.12, "A5", 0.12, 0.16, "seno")
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_guante():
    p = _nuevo_buffer(0.38)
    for i, nota in enumerate(("C5", "E5", "G5", "C6")):
        _agregar(p, i * 0.07, nota, 0.20, 0.13, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_motor():
    p = _nuevo_buffer(0.45)
    _agregar(p, 0.0, "D2", 0.40, 0.18, "sierra")
    _agregar(p, 0.12, "A2", 0.30, 0.14, "cuadrada", 0.5)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_ventilador_off():
    p = _nuevo_buffer(0.45)
    _agregar(p, 0.0, "A4", 0.10, 0.14, "cuadrada", 0.5)
    _agregar(p, 0.10, "E4", 0.10, 0.14, "cuadrada", 0.5)
    _agregar(p, 0.20, "A3", 0.20, 0.14, "triangulo")
    _agregar_ruido(p, 0.0, 0.20, 0.06, random.Random(7))
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_ventilador_on():
    p = _nuevo_buffer(0.35)
    _agregar(p, 0.0, "A3", 0.10, 0.12, "triangulo")
    _agregar(p, 0.10, "E4", 0.10, 0.12, "cuadrada", 0.5)
    _agregar(p, 0.20, "A4", 0.12, 0.12, "cuadrada", 0.5)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_meta():
    p = _nuevo_buffer(0.65)
    for i, nota in enumerate(("C5", "E5", "G5", "C6")):
        _agregar(p, i * 0.09, nota, 0.28, 0.16, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_nivel_completo():
    p = _nuevo_buffer(1.1)
    for i, nota in enumerate(("C5", "E5", "G5", "C6", "G5", "C6")):
        _agregar(p, i * 0.11, nota, 0.40, 0.15, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_alerta():
    p = _nuevo_buffer(0.28)
    _agregar(p, 0.0, "A5", 0.08, 0.14, "cuadrada", 0.25)
    _agregar(p, 0.14, "A5", 0.08, 0.14, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_golpe_jefe():
    p = _nuevo_buffer(0.35)
    _agregar(p, 0.0, "C4", 0.10, 0.20, "sierra")
    _agregar_ruido(p, 0.0, 0.12, 0.15, random.Random(12))
    _agregar(p, 0.10, "C6", 0.10, 0.13, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_derrota_jefe():
    p = _nuevo_buffer(0.6)
    for i, nota in enumerate(("E4", "C4", "A3")):
        _agregar(p, i * 0.14, nota, 0.25, 0.16, "triangulo")
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_menu():
    p = _nuevo_buffer(0.08)
    _agregar(p, 0.0, "E5", 0.05, 0.08, "cuadrada", 0.5)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


def _sonido_seleccion():
    p = _nuevo_buffer(0.18)
    _agregar(p, 0.0, "A5", 0.08, 0.13, "cuadrada", 0.25)
    _agregar(p, 0.07, "E6", 0.10, 0.12, "cuadrada", 0.25)
    return pygame.mixer.Sound(buffer=_a_bytes(p))


class Audio:
    def __init__(self):
        if pygame.mixer.get_init() is None:
            pygame.mixer.init(FRECUENCIA_MUESTREO, -16, 1, 512)
        formato = pygame.mixer.get_init()
        if formato is None:
            raise RuntimeError("sin audio")
        if formato[0] != FRECUENCIA_MUESTREO or formato[2] != 1:
            pygame.mixer.quit()
            pygame.mixer.init(FRECUENCIA_MUESTREO, -16, 1, 512)
        pygame.mixer.set_num_channels(24)

        self.activo = True
        self.musicas = {
            "nivel": _generar_musica(),
            "jefe": _generar_musica_jefe(),
            "creditos": _generar_musica_creditos(),
        }
        self.musica = self.musicas["nivel"]
        self.canal_musica = None
        self.nombre_musica = None
        self.volumen_musica = 0.7
        self.volumen_efectos = 0.8

        self.sonidos = {
            "salto": _sonido_salto(),
            "aterrizaje": _sonido_aterrizaje(),
            "resorte": _sonido_resorte(),
            "paso": _sonido_paso(),
            "engrane": _sonido_engrane(),
            "banderin": _sonido_banderin(),
            "viento": _sonido_viento(),
            "gato": _sonido_gato(),
            "palomas": _sonido_palomas(),
            "reaparecer": _sonido_reaparecer(),
            "enchufe": _sonido_enchufe(),
            "foco": _sonido_foco(),
            "victoria": _sonido_victoria(),
            "pulso": _sonido_pulso(),
            "guante": _sonido_guante(),
            "motor": _sonido_motor(),
            "ventilador_off": _sonido_ventilador_off(),
            "ventilador_on": _sonido_ventilador_on(),
            "meta": _sonido_meta(),
            "nivel_completo": _sonido_nivel_completo(),
            "alerta": _sonido_alerta(),
            "golpe_jefe": _sonido_golpe_jefe(),
            "victoria_jefe": _sonido_victoria(),
            "derrota_jefe": _sonido_derrota_jefe(),
            "menu": _sonido_menu(),
            "seleccion": _sonido_seleccion(),
            "fanfarria_cierre": _generar_fanfarria_cierre(),
        }
        self._base_volumen = {}
        for nombre, sonido in self.sonidos.items():
            self._base_volumen[nombre] = 0.22 if nombre == "paso" else 0.55
        self.letras = [_sonido_letra(i) for i in range(4)]
        self._base_letras = 0.55
        self.indice_letra = 0
        self._aplicar_volumen_efectos()

    def _volumen_musica_actual(self):
        return min(1.0, 0.32 * (self.volumen_musica / 0.7))

    def _aplicar_volumen_musica(self):
        if self.canal_musica is not None:
            self.canal_musica.set_volume(self._volumen_musica_actual())

    def _aplicar_volumen_efectos(self):
        factor = self.volumen_efectos / 0.8
        for nombre, sonido in self.sonidos.items():
            sonido.set_volume(min(1.0, self._base_volumen[nombre] * factor))
        for sonido in self.letras:
            sonido.set_volume(min(1.0, self._base_letras * factor))

    def set_volumen_musica(self, valor):
        self.volumen_musica = max(0.0, min(1.0, float(valor)))
        self._aplicar_volumen_musica()

    def set_volumen_efectos(self, valor):
        self.volumen_efectos = max(0.0, min(1.0, float(valor)))
        self._aplicar_volumen_efectos()

    def iniciar_musica(self, nombre="nivel"):
        if not self.activo:
            return
        if nombre not in self.musicas:
            nombre = "nivel"
        self.detener_musica()
        self.nombre_musica = nombre
        self.canal_musica = self.musicas[nombre].play(loops=-1)
        self._aplicar_volumen_musica()

    def detener_musica(self):
        if not self.activo:
            return
        if self.canal_musica is not None:
            self.canal_musica.stop()
            self.canal_musica = None
            self.nombre_musica = None

    def pausar(self):
        if self.activo and self.canal_musica is not None:
            self.canal_musica.pause()

    def reanudar(self):
        if self.activo and self.canal_musica is not None:
            self.canal_musica.unpause()

    def evento(self, nombre):
        if not self.activo:
            return
        if nombre in ("enchufe", "meta", "arena"):
            self.detener_musica()
        if nombre == "letra":
            self.letras[self.indice_letra].play()
            self.indice_letra = (self.indice_letra + 1) % 4
            return
        sonido = self.sonidos.get(nombre)
        if sonido is not None:
            sonido.play()

    def reiniciar(self):
        if not self.activo:
            return
        self.detener_musica()
        self.indice_letra = 0
        self.iniciar_musica("nivel")


class AudioSilencioso:
    activo = False

    def iniciar_musica(self, nombre="nivel"):
        pass

    def detener_musica(self):
        pass

    def pausar(self):
        pass

    def reanudar(self):
        pass

    def evento(self, nombre):
        pass

    def reiniciar(self):
        pass

    def set_volumen_musica(self, valor):
        pass

    def set_volumen_efectos(self, valor):
        pass


def crear_audio():
    try:
        return Audio()
    except Exception:
        return AudioSilencioso()
