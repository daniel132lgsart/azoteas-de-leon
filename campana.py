"""
Datos de la campaña de Azoteas de León
======================================

Cinco niveles, una sola dificultad y objetivos de recorrido suaves.
Los tiempos del jefe son independientes (45 s duros).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class NivelInfo:
    indice: int
    id: str
    nombre: str
    objetivo: float | None
    tema: str
    es_jefe: bool = False


NIVELES = (
    NivelInfo(0, "1-1", "El letrero de León", None, "letrero"),
    NivelInfo(1, "1-2", "Los Andamios de la Obra", 40.0, "andamios"),
    NivelInfo(2, "1-3", "Cables y Vendaval", 45.0, "vendaval"),
    NivelInfo(3, "1-4", "Luces de Marquesina", 50.0, "marquesina"),
    NivelInfo(4, "1-5", "La Última Función", 45.0, "funcion", True),
)

TOTAL = len(NIVELES)


def info(indice):
    return NIVELES[indice]


def etiqueta_objetivo(objetivo):
    return "" if objetivo is None else f"OBJETIVO {objetivo:.0f} s"


def continuar_desde(guardado):
    """Nivel que debe abrir «Continuar»; None si la campaña está completa."""
    return guardado.siguiente_pendiente()


def nivel_desbloqueado(guardado, indice):
    return guardado.desbloqueado(indice)
