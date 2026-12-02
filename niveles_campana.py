"""
Construcción de los niveles 1-2 a 1-5
=====================================

Cada función devuelve una DefinicionNivel lista para el motor de campaña.
Los recorridos están pensados para que un jugador que espera los toldos
móviles y las ráfagas ronde el objetivo de tiempo. Los objetivos no
hacen fallar el nivel; solo el jefe tiene límite duro.
"""

import pygame

from campana_nivel import (
    Banderin, DefinicionNivel, GuanteObjeto, Meta, Motor, PlataformaMovil,
    Plataforma, RefugioViento, SistemaViento, Ventilador, VientoVendaval,
)
from campana_mecanicas import (
    CajaFusibles, CableCortocircuito, CornisaFragil, DronInspeccion, DronLimpieza,
    DuctoChispa, EngraneSuelto, Extractor, RobotCompactador, TabiqueRompible,
    TechoSolido, ZonaSecreta,
)

Y = 420


def P(x, y, ancho, alto=120, tipo="techo"):
    return Plataforma(x, y, ancho, alto, tipo)


def M(x, y, ancho, eje, amplitud, velocidad, fase=0.0):
    return PlataformaMovil(x, y, ancho, 12, eje, amplitud, velocidad, fase)


def E(x, y, ancho, amplitud, velocidad, fase=0.0):
    return PlataformaMovil(x, y, ancho, 14, "y", amplitud, velocidad, fase, "elevador")


def pared_inicio():
    return [pygame.Rect(0, 320, 20, 100)]


def pared_final(ancho_mundo):
    return [pygame.Rect(ancho_mundo - 20, 340, 20, 120)]


def construir_1_2():
    mundo_ancho = 5600
    mundo_alto = 1700

    # Tramo 1: azotea de entrada y cajas de fusibles.
    entrada = P(0, 1500, 2900, 120, "andamio")

    # Tramo 2: torre de tres alturas y tres toldos elevadores.
    l1 = P(1900, 1200, 1000, 20, "andamio")
    l2 = P(1900, 900, 1000, 20, "andamio")
    l3 = P(1900, 600, 1000, 20, "andamio")
    elevadores = [
        E(1750, 1350, 150, 150, 1.5, 2.886),  # 1500 <-> 1200
        E(2600, 1050, 150, 150, 1.5, 2.421),  # 1200 <-> 900
        E(1800, 750, 150, 150, 1.5, 5.987),   # 900 <-> 600
    ]

    # Tramo 3: pasillo de instalaciones, techo bajo, ductos y tabique.
    corredor = P(2900, 600, 1550, 20, "andamio")
    techo_izq = TechoSolido(3000, 520, 520, 35, "ducto")
    tabique = TabiqueRompible(3520, 531, 112, 24)
    techo_der = TechoSolido(3632, 520, 838, 35, "ducto")
    pasarela = P(3450, 500, 900, 16, "pasarela")
    ductos = [
        DuctoChispa(3120, 600, desfase=0.0),
        DuctoChispa(3380, 600, desfase=1.2),
        DuctoChispa(3780, 600, desfase=2.0),
        DuctoChispa(4100, 600, desfase=0.6),
    ]

    # Tramo 4: descenso de toldos pequeños, drones y puerta iluminada.
    inicio_descenso = P(4450, 600, 450, 20, "andamio")
    toldos = [
        P(4920, 720, 130, 14, "toldo"),
        P(4740, 840, 120, 14, "toldo"),
        P(5000, 960, 120, 14, "toldo"),
        P(4780, 1080, 120, 14, "toldo"),
        P(5000, 1200, 130, 14, "toldo"),
        P(4750, 1320, 130, 14, "toldo"),
    ]
    plataforma_engrane = P(4950, 450, 180, 12, "andamio")
    piso_puerta = P(4550, 1450, 900, 120, "suelo")

    suelos = [
        entrada, l1, l2, l3, corredor, pasarela, inicio_descenso,
        *toldos, plataforma_engrane, piso_puerta,
    ]

    paredes = [
        pygame.Rect(0, 0, 20, 1700),
        pygame.Rect(5580, 0, 20, 1700),
        pygame.Rect(2890, 600, 14, 900),
    ]

    cajas = [
        CajaFusibles(520, 1320, "bateria"),
        CajaFusibles(860, 1310, "engrane"),
    ]
    enemigos = [
        DronLimpieza(700, 1500, radio=150, velocidad=1.15),
        RobotCompactador(2250, 1200, 2050, 2450, velocidad=55),
        RobotCompactador(2450, 900, 2050, 2500, velocidad=50),
        DronInspeccion(4850, 520, radio_x=55, amplitud=12, velocidad=1.4, fase=0.0),
        DronInspeccion(4920, 820, radio_x=70, amplitud=26, velocidad=1.5, fase=1.3),
        DronInspeccion(4800, 1060, radio_x=65, amplitud=24, velocidad=1.2, fase=2.4),
    ]

    engranes = [
        EngraneSuelto(3600, 500),
        EngraneSuelto(3760, 500),
        EngraneSuelto(3860, 500),
        EngraneSuelto(5040, 450),
    ]

    banderines = [
        Banderin(2200, 600, 2240, 600),
    ]
    meta = Meta(5150, 1360, 60, 90, "salida")

    decoracion = [
        {"tipo": "sign", "x": 220, "y": 1400, "texto": "OBRA · CUIDADO"},
        {"tipo": "sign", "x": 1530, "y": 1400, "texto": "TORRE DE ANDAMIOS"},
        {"tipo": "sign", "x": 2280, "y": 1350, "texto": "SUBE EN LOS TOLDOS"},
        {"tipo": "sign", "x": 2980, "y": 565, "texto": "PASILLO"},
        {"tipo": "sign", "x": 4460, "y": 540, "texto": "DESCENSO"},
        {"tipo": "sign", "x": 5050, "y": 1300, "texto": "SALIDA"},
        {"tipo": "flecha", "x": 2180, "y": 560, "texto": "BANDERÍN"},
    ]

    zona_secreta = ZonaSecreta(3450, 470, 900, 50)

    return DefinicionNivel(
        "1-2", "Los Andamios de la Obra", 40.0, "andamios",
        mundo_ancho, (90, 1500), suelos, paredes, elevadores, [],
        banderines, meta,
        decoracion=decoracion,
        mundo_alto=mundo_alto,
        camara_vertical=True,
        cajas=cajas,
        enemigos=enemigos,
        ductos=ductos,
        techos=[techo_izq, tabique, techo_der],
        engranes=engranes,
        zona_secreta=zona_secreta,
        engranes_total=5,
        mensaje_inicial="Golpea las cajas con «?» desde abajo; la batería abre el secreto.",
    )


def construir_1_3():
    """Cables y Vendaval: viento bidireccional, drones y cornisas frágiles."""
    mundo_ancho = 7000

    # --- Tramo 1: refugio del tinaco (8-10 s) --------------------------
    inicio = P(0, Y, 1600, 120, "azotea")
    lanzamiento = P(1780, Y, 320, 20, "azotea")

    # --- Tramo 2: puente de drones (12-14 s) ---------------------------
    descanso = P(2800, Y, 600, 20, "azotea")

    # --- Tramo 3: cornisas frágiles (11-14 s) ---------------------------
    cornisas = [
        CornisaFragil(3480, 400, 76),
        CornisaFragil(3610, 390, 70),
        CornisaFragil(3740, 404, 64),
        CornisaFragil(3870, 394, 70),
        # Descanso fijo a mitad de la secuencia: placa metálica atornillada.
        P(3980, 408, 140, 16, "placa_metal"),
        CornisaFragil(4130, 392, 70),
        CornisaFragil(4260, 406, 64),
        CornisaFragil(4390, 398, 70),
        CornisaFragil(4520, 412, 70),
    ]

    # --- Tramo 4: gran salto con viento a favor (9-12 s) ----------------
    carrera_final = P(4700, Y, 500, 20, "azotea")
    llegada = P(5880, Y, 1120, 120, "azotea")

    suelos = [inicio, lanzamiento, descanso, *cornisas, carrera_final, llegada]
    paredes = [pygame.Rect(0, 0, 20, 540), pygame.Rect(6980, 0, 20, 540)]

    # Tinacos y chimeneas: sólidos y con refugio a sotavento.
    refugios = [
        RefugioViento(650, Y, 70, 72, "tinaco", -1, 150, solido=False),
        RefugioViento(1100, Y, 70, 72, "tinaco", -1, 150, solido=False),
        RefugioViento(3300, Y, 60, 64, "chimenea", -1, 160),
        RefugioViento(6250, Y, 60, 88, "chimenea", 1, 160),
    ]

    # Ciclo rojo (en contra) y turquesa (a favor).
    vientos = [
        VientoVendaval((220, 0, 1400, 500), -1, 0.0),
        VientoVendaval((1800, 0, 1300, 500), -1, 2.6, config={"fuerza_suelo": 0.0, "fuerza_aire": 0.0}),
        VientoVendaval((3400, 0, 1400, 500), -1, 1.4),
        VientoVendaval((5100, 0, 1300, 500), 1, 0.5),
    ]

    cajas = [CajaFusibles(980, 300, "bateria")]

    enemigos = [
        # Puente: diagonal descendente, oscilaciones cortas.
        DronInspeccion(2260, 350, radio_x=8, amplitud=5, velocidad=1.2, fase=0.0),
        DronInspeccion(2470, 370, radio_x=8, amplitud=5, velocidad=1.35, fase=0.8),
        DronInspeccion(2660, 390, radio_x=8, amplitud=5, velocidad=1.5, fase=1.6),
        # Salto final: dos drones que sostienen el cruce.
        DronInspeccion(5440, 350, radio_x=20, amplitud=5, velocidad=1.25, fase=0.4),
        DronInspeccion(5710, 380, radio_x=20, amplitud=5, velocidad=1.4, fase=1.2),
    ]

    engranes = [
        EngraneSuelto(3560, 300),
        EngraneSuelto(3800, 300),
        EngraneSuelto(4040, 300),
    ]

    banderines = [Banderin(3150, Y, 3180, Y)]
    meta = Meta(6300, 330, 46, 90, "salida")

    decoracion = [
        {"tipo": "sign", "x": 170, "y": 290, "texto": "CABLES Y VENDAVAL"},
        {"tipo": "sign", "x": 610, "y": 300, "texto": "REFUGIO · TINACO"},
        {"tipo": "sign", "x": 1830, "y": 300, "texto": "PUENTE DE DRONES"},
        {"tipo": "sign", "x": 2960, "y": 300, "texto": "CORNISAS FRÁGILES"},
        {"tipo": "sign", "x": 4720, "y": 300, "texto": "SALTO CON VIENTO A FAVOR"},
        {"tipo": "flecha", "x": 6200, "y": 300, "texto": "SALIDA"},
    ]

    return DefinicionNivel(
        "1-3", "Cables y Vendaval", 45.0, "vendaval", mundo_ancho,
        (100, Y), suelos, paredes, [], [], banderines, meta,
        decoracion=decoracion,
        cajas=cajas,
        enemigos=enemigos,
        engranes=engranes,
        engranes_total=3,
        mensaje_inicial="Rojo apunta a la izquierda: en contra. Turquesa a la derecha: a favor. Refúgiate tras los tinacos.",
        vientos_vendaval=vientos,
        refugios=refugios,
        restaurar_cornisas=True,
    )


def construir_1_4():
    """Luces de Marquesina: noche, neón, cables y toldos."""
    mundo_ancho = 6000

    # --- Tramo 1: corredor de luces y carcasas -------------------------
    inicio = P(0, Y, 1600, 120, "marquesina")
    # Atajo opcional sobre el tabique.
    atajo = P(1250, 300, 190, 16, "marquesina")
    techos = [TabiqueRompible(1250, 360, 110, 20)]

    # --- Tramo 2: cruce de toldos con vendaval --------------------------
    salida_toldos = P(1600, Y, 200, 20, "marquesina")
    descanso = P(2300, Y, 700, 20, "marquesina")
    ducto_ledge = P(1980, Y, 140, 20, "marquesina")
    ductos = [DuctoChispa(2050, Y, desfase=0.0, calma=1.5, aviso=0.5, chispa=1.5)]
    toldos = [
        M(1900, 370, 200, "x", 80, 0.8, 0.0),
        PlataformaMovil(2150, 350, 180, 12, "y", 50, 0.9, 0.4, "toldo"),
    ]

    # --- Tramo 3: laberinto de la marquesina ---------------------------
    bajo = P(3100, Y, 100, 20, "marquesina")
    cornisas = [
        CornisaFragil(3300, 400, 76),
        CornisaFragil(3440, 390, 70),
        CornisaFragil(3580, 404, 64),
        CornisaFragil(3720, 394, 70),
        CornisaFragil(3860, 406, 64),
    ]
    rejoin = P(4000, Y, 600, 20, "marquesina")
    altos = [
        P(3200, 360, 150, 16, "marquesina"),
        P(3360, 340, 140, 16, "marquesina"),
        P(3520, 320, 140, 16, "marquesina"),
        P(3680, 300, 150, 16, "marquesina"),
        P(3840, 320, 150, 16, "marquesina"),
    ]
    cables = [
        CableCortocircuito(3220, 360, 110, 12, 0.0),
        CableCortocircuito(3540, 320, 100, 12, 0.8),
        CableCortocircuito(3700, 300, 110, 12, 1.6),
    ]

    # --- Tramo 4: recta final al cine -----------------------------------
    final_rest = P(4600, Y, 220, 20, "marquesina")
    escalera = [
        P(4800, 400, 160, 16, "marquesina"),
        P(5000, 380, 160, 16, "marquesina"),
        P(5200, 360, 160, 16, "marquesina"),
        P(5400, 340, 160, 16, "marquesina"),
        P(5600, 320, 160, 16, "marquesina"),
        P(5780, 300, 260, 20, "marquesina"),
    ]

    suelos = [inicio, atajo, salida_toldos, ducto_ledge, descanso, bajo, *cornisas, rejoin,
              *altos, final_rest, *escalera]
    paredes = [pygame.Rect(0, 0, 20, 540), pygame.Rect(5980, 0, 20, 540)]

    vientos = [
        VientoVendaval((1800, 0, 1200, 500), -1, 0.0),
        VientoVendaval((4600, 0, 1300, 500), 1, 0.5),
    ]

    cajas = [
        CajaFusibles(500, 300, "bateria"),
        CajaFusibles(900, 300, "engrane"),
    ]
    enemigos = [
        RobotCompactador(1150, Y, 1050, 1250, velocidad=42),
        DronLimpieza(1350, Y, radio=90, velocidad=1.1, fase=0.0),
        DronLimpieza(1460, Y, radio=90, velocidad=1.25, fase=0.7),
        DronLimpieza(1570, Y, radio=90, velocidad=1.4, fase=1.4),
        DronInspeccion(4900, 330, radio_x=26, amplitud=8, velocidad=1.3, fase=0.0),
        DronInspeccion(5150, 315, radio_x=26, amplitud=8, velocidad=1.45, fase=0.8),
        DronInspeccion(5400, 300, radio_x=26, amplitud=8, velocidad=1.6, fase=1.6),
    ]
    engranes = [
        EngraneSuelto(3390, 280),
        EngraneSuelto(3570, 260),
        EngraneSuelto(3870, 260),
        EngraneSuelto(4050, 220),
    ]

    banderines = [Banderin(2950, Y, 2980, Y)]
    meta = Meta(5900, 210, 46, 90, "salida")

    decoracion = [
        {"tipo": "sign", "x": 160, "y": 280, "texto": "LUCES DE MARQUESINA"},
        {"tipo": "sign", "x": 1100, "y": 270, "texto": "CARCASAS · CUIDADO"},
        {"tipo": "sign", "x": 1880, "y": 290, "texto": "TOLDOS + VIENTO"},
        {"tipo": "sign", "x": 3180, "y": 250, "texto": "CABLES · 3.5 s"},
        {"tipo": "sign", "x": 4620, "y": 280, "texto": "SUBIDA AL CINE"},
        {"tipo": "flecha", "x": 5820, "y": 260, "texto": "CINE"},
    ]

    return DefinicionNivel(
        "1-4", "Luces de Marquesina", 50.0, "marquesina", mundo_ancho,
        (100, Y), suelos, paredes, toldos, [], banderines, meta,
        decoracion=decoracion,
        cajas=cajas,
        enemigos=enemigos,
        techos=techos,
        engranes=engranes,
        engranes_total=4,
        mensaje_inicial="Cables: 1.5 s apagado, 0.5 s aviso, 1.5 s encendido. Los focos avisan.",
        vientos_vendaval=vientos,
        cables=cables,
        ductos=ductos,
        restaurar_cornisas=True,
    )


def construir_1_5():
    """La Última Función: arsenal, extractores y subida a la arena."""
    mundo_ancho = 5200
    cornisas = [
        CornisaFragil(2170, 400, 70),
        CornisaFragil(2300, 390, 70),
        CornisaFragil(2720, 400, 70),
        CornisaFragil(2850, 390, 70),
        CornisaFragil(3220, 400, 70),
        CornisaFragil(3350, 390, 70),
        CornisaFragil(3450, 400, 70),
    ]
    suelos = [
        P(0, Y, 1500, 120, "funcion"),
        P(1500, 400, 600, 16, "funcion"),
        P(2100, 380, 500, 16, "funcion"),
        P(2600, 400, 500, 16, "funcion"),
        P(3100, 380, 600, 16, "funcion"),
        P(3700, 380, 400, 16, "funcion"),
        P(4480, 340, 220, 16, "funcion"),
        P(4750, Y, 450, 20, "funcion"),
        *cornisas,
    ]
    cables = [
        CableCortocircuito(2300, 380, 100, 12, 0.0),
        CableCortocircuito(2900, 380, 100, 12, 1.0),
        CableCortocircuito(3300, 380, 100, 12, 2.0),
    ]
    extractores = [
        Extractor(1950, 400, -1, 220, 680.0),
        Extractor(2800, 400, 1, 220, 700.0),
        Extractor(3400, 380, -1, 220, 700.0),
    ]
    cajas = [
        CajaFusibles(500, 300, "guante"),
        CajaFusibles(900, 300, "bateria"),
    ]
    enemigos = [
        RobotCompactador(1150, Y, 900, 1300, velocidad=52),
        RobotCompactador(1400, Y, 1150, 1480, velocidad=58),
        DronLimpieza(1200, 400, radio=80, velocidad=1.15, fase=0.0),
        DronLimpieza(1350, 400, radio=80, velocidad=1.3, fase=0.7),
        DronLimpieza(1500, 400, radio=80, velocidad=1.45, fase=1.4),
        DronInspeccion(4050, 330, radio_x=20, amplitud=6, velocidad=1.2, fase=0.0),
        DronInspeccion(4300, 315, radio_x=20, amplitud=6, velocidad=1.4, fase=0.9),
    ]
    toldos = [
        M(3900, 360, 160, "x", 80, 0.8, 0.0),
        M(4200, 350, 160, "x", 70, 0.9, 0.5),
        M(4600, 335, 140, "y", 35, 0.9, 0.2),
    ]
    banderines = [Banderin(4780, Y, 4810, Y)]
    meta = Meta(4900, 330, 46, 90, "arena")
    decoracion = [
        {"tipo": "sign", "x": 300, "y": 280, "texto": "ARSENAL · E DISPARA"},
        {"tipo": "sign", "x": 1850, "y": 300, "texto": "EXTRACTOR · CAJA A TIRO"},
        {"tipo": "sign", "x": 3650, "y": 300, "texto": "SUBIDA A LA ARENA"},
        {"tipo": "flecha", "x": 4850, "y": 330, "texto": "ARENA"},
    ]
    return DefinicionNivel(
        "1-5", "La Última Función", 45.0, "funcion", mundo_ancho,
        (100, Y), suelos, pared_inicio() + pared_final(mundo_ancho), toldos,
        [], banderines, meta,
        decoracion=decoracion, cajas=cajas, enemigos=enemigos,
        engranes_total=0, mensaje_inicial="Recoge el guante y dispara con E. Las chispas rebotan.",
        cables=cables, extractores=extractores, restaurar_cornisas=True,
        vientos_vendaval=[], refugios=[],
    )


def construir(indice):
    constructores = {
        1: construir_1_2,
        2: construir_1_3,
        3: construir_1_4,
        4: construir_1_5,
    }
    if indice not in constructores:
        raise ValueError("ese nivel no usa el motor de campaña")
    return constructores[indice]()






