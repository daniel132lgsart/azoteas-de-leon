"""
Pruebas del guardado con carpeta primaria denegada
==================================================

Ejecutar:
    .\\.venv\\Scripts\\python.exe pruebas_guardado.py

Usa dos carpetas temporales: una para %APPDATA% y otra para %LOCALAPPDATA%.
Simula PermissionError al crear o escribir la primera, comprueba el flujo
1-1 -> ¡ENTREGADO! -> Continuar -> 1-2 y reabre el juego desde el guardado
alternativo. También comprueba que una copia vieja en la primaria no pisa
el guardado nuevo y que, si fallan las dos, el aviso aparece una sola vez.
"""

import os
import shutil
import tempfile
import time
from pathlib import Path

BASE_TEMPORAL = tempfile.mkdtemp(prefix="azoteas_guardado_")
os.environ["APPDATA"] = os.path.join(BASE_TEMPORAL, "roaming")
os.environ["LOCALAPPDATA"] = os.path.join(BASE_TEMPORAL, "local")
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

import escenas
import guardado
import juego

DT = 1 / 60
FALLOS = []


def comprobar(condicion, mensaje):
    if condicion:
        print(f"  OK  {mensaje}")
    else:
        FALLOS.append(mensaje)
        print(f"  FALLO  {mensaje}")


def preparar_rutas(nombre):
    """Dos rutas de prueba independientes, una por ubicación de Windows."""
    raiz = Path(BASE_TEMPORAL) / nombre
    primaria = raiz / "Roaming" / "AzoteasDeLeon" / "guardado.json"
    alternativa = raiz / "Local" / "AzoteasDeLeon" / "guardado.json"
    guardado.RUTA_PREDETERMINADA = primaria
    guardado.RUTA_ALTERNATIVA = alternativa
    return primaria, alternativa


def terminar_1_1(j, tiempo=15.0):
    j.iniciar_nivel(0)
    partida = j.escena
    partida.mundo.estado = "fin"
    partida.mundo.tiempo_final = tiempo
    partida.actualizar(DT)


def pulsar_continuar(j):
    j.escena.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))


def probar_flujo_permiso_denegado():
    print("Flujo completo con permiso denegado en la carpeta primaria")
    primaria, alternativa = preparar_rutas("flujo")
    original_mkdir = Path.mkdir

    def mkdir_denegado(self, *args, **kwargs):
        objetivo = os.path.normcase(os.path.abspath(str(self)))
        negado = os.path.normcase(os.path.abspath(str(primaria.parent)))
        if objetivo == negado or objetivo.startswith(negado + os.sep):
            raise PermissionError(13, "Acceso denegado", str(self))
        return original_mkdir(self, *args, **kwargs)

    Path.mkdir = mkdir_denegado
    try:
        j = juego.Juego()
        terminar_1_1(j)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel),
                  "el 1-1 termina en la tarjeta de resultado")
        comprobar(getattr(j.escena, "datos", {}).get("titulo") == "¡ENTREGADO!",
                  "la tarjeta muestra ¡ENTREGADO!")
        comprobar(j.guardado.ruta == alternativa,
                  "el guardado usó la ruta alternativa")
        comprobar(alternativa.exists(), "el JSON alternativo existe")
        comprobar(not primaria.exists(), "no se creó el archivo primario")
        comprobar(j.guardado.progreso() == 1, "el 1-1 quedó registrado en memoria")
        j.escena.dibujar(j.lienzo)

        pulsar_continuar(j)
        comprobar(isinstance(j.escena, escenas.PartidaNivel)
                  and j.escena.indice == 1,
                  "Continuar abre el 1-2")
        for _ in range(30):
            j.escena.actualizar(DT)
        comprobar(j.guardado.progreso() == 1 and not j.guardado.esta_completado(1),
                  "jugar el 1-2 no altera el 1/5 guardado")

        j2 = juego.Juego()
        comprobar(j2.guardado.progreso() == 1,
                  "al reabrir, el progreso es 1/5")
        comprobar(j2.guardado.ruta == alternativa,
                  "al reabrir se carga la copia alternativa")
        comprobar(j2.guardado.esta_completado(0),
                  "al reabrir, el 1-1 sigue completado")
        comprobar(any(opcion.startswith("CONTINUAR (1-2)")
                      for opcion in j2.escena.opciones),
                  "el menú reabierto ofrece Continuar 1-2")
        j2.escena.dibujar(j2.lienzo)
    finally:
        Path.mkdir = original_mkdir


def probar_copia_anterior():
    print("Copia anterior en la primaria y copia nueva en la alternativa")
    primaria, alternativa = preparar_rutas("copias")

    g_primaria = guardado.Guardado(primaria)
    g_primaria.guardar()  # 0/5, copia vieja
    time.sleep(0.02)
    g_alternativa = guardado.Guardado(alternativa)
    g_alternativa.completar(0, 12.0)  # 1/5, copia nueva

    comprobar(primaria.exists() and alternativa.exists(),
              "existen las dos copias en carpetas distintas")
    cargado = guardado.Guardado()
    comprobar(cargado.progreso() == 1,
              "se carga el progreso 1/5 de la copia nueva")
    comprobar(cargado.ruta == alternativa,
              "la ruta activa es la alternativa")
    comprobar(cargado.esta_completado(0), "el nivel 1-1 cargado está completado")
    comprobar(not cargado.esta_completado(1), "el nivel 1-2 no está completado")

    solo_primaria = guardado.Guardado(primaria)
    comprobar(solo_primaria.progreso() == 0,
              "la copia vieja primaria se conserva sin modificar")


def probar_sin_disco_aviso_una_vez():
    print("Sin ninguna ruta disponible: seguir jugando y avisar una vez")
    preparar_rutas("sin_disco")
    original = guardado.Guardado._escribir_archivo

    def escribir_denegado(self, ruta, contenido):
        raise PermissionError(13, "Acceso denegado", str(ruta))

    guardado.Guardado._escribir_archivo = escribir_denegado
    try:
        j = juego.Juego()
        terminar_1_1(j)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel),
                  "el 1-1 termina sin lanzar PermissionError")
        comprobar(j.escena.datos.get("titulo") == "¡ENTREGADO!",
                  "la tarjeta ¡ENTREGADO! sigue apareciendo")
        comprobar(j.guardado.solo_sesion, "el guardado queda en modo de sesión")
        comprobar(j.guardado.ultimo_guardado_ok is False,
                  "se registró el fallo de disco")
        comprobar(j.escena.aviso_guardado is True,
                  "la tarjeta muestra el aviso de sesión")
        comprobar(not j.guardado.aviso_sesion_pendiente,
                  "el aviso se consume para no repetirse")
        j.escena.dibujar(j.lienzo)

        pulsar_continuar(j)
        comprobar(isinstance(j.escena, escenas.PartidaNivel)
                  and j.escena.indice == 1,
                  "sin disco, Continuar abre igualmente el 1-2")
        for _ in range(30):
            j.escena.actualizar(DT)

        # Terminar el 1-2 en memoria no debe volver a mostrar el aviso.
        j.escena.mundo.estado = "completado"
        j.escena.mundo.tiempo_final = 20.0
        j.escena.actualizar(DT)
        comprobar(isinstance(j.escena, escenas.ResultadoNivel),
                  "el 1-2 termina en su tarjeta")
        comprobar(j.escena.aviso_guardado is False,
                  "el aviso de sesión no se repite")
        j.escena.dibujar(j.lienzo)
    finally:
        guardado.Guardado._escribir_archivo = original


def main():
    print(f"Carpetas de prueba: {BASE_TEMPORAL}")
    try:
        probar_flujo_permiso_denegado()
        probar_copia_anterior()
        probar_sin_disco_aviso_una_vez()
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
    print("TODAS LAS PRUEBAS DE GUARDADO PASARON")
    shutil.rmtree(BASE_TEMPORAL, ignore_errors=True)


if __name__ == "__main__":
    main()
