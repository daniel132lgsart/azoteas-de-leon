"""Valores ajustables del nivel 1-3 «Cables y Vendaval».

Todo lo que define la fuerza del viento y el ritmo de las cornisas está aquí.
Los demás niveles no leen este archivo.
"""

# Viento: se aplica como una velocidad de arrastre con aceleración.
# - fuerza_*: aceleración horizontal (px/s²) durante la ráfaga.
# - extra_*: velocidad de arrastre máxima añadida (px/s).
# - frenado: cuánto tarda el arrastre en desaparecer al salir de la ráfaga
#   o al entrar en un refugio (px/s²).
VIENTO_1_3 = {
    "calma": 2.4,
    "aviso": 1.0,
    "rafaga": 1.8,
    "fuerza_suelo": 950.0,
    "fuerza_aire": 820.0,
    "extra_suelo": 150.0,
    "extra_aire": 200.0,
    "frenado": 700.0,
    "margen_cabeza": 7,
    "ancho_zona": 150,
}

# Las cornisas empiezan a crujir al aterrizar y caen tras este tiempo.
CORNISA_1_3 = {
    "cuenta": 1.2,
    "caida": 0.55,
}
