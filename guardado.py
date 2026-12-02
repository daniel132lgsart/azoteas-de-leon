"""
Guardado local de Azoteas de León
=================================

La ruta principal es %APPDATA%\\AzoteasDeLeon\\guardado.json. Si Windows
niega crear la carpeta o escribir allí, se intenta la misma carpeta dentro
de %LOCALAPPDATA%. Los dos archivos se conservan; al abrir el juego se elige
el guardado válido más reciente (por la marca guardado_en o por la fecha del
archivo).

Si las dos rutas fallan, la partida continúa en memoria y la interfaz avisa
una sola vez de que el progreso solo se conservará durante esa sesión.

Las pruebas pueden crear un Guardado con una ruta explícita o con dos rutas
temporales.
"""

import json
import os
import time
from pathlib import Path


def _ruta_en(base, subcarpeta):
    if base:
        return Path(base) / "AzoteasDeLeon" / "guardado.json"
    return Path.home() / subcarpeta / "AzoteasDeLeon" / "guardado.json"


RUTA_PREDETERMINADA = _ruta_en(os.environ.get("APPDATA"), "AppData/Roaming")
RUTA_ALTERNATIVA = _ruta_en(os.environ.get("LOCALAPPDATA"), "AppData/Local")

NIVELES = 5
AJUSTES_INICIALES = {
    "musica": 0.7,
    "efectos": 0.8,
    "pantalla_completa": False,
}


class Guardado:
    def __init__(self, ruta=None, ruta_alternativa=None):
        if ruta is None:
            rutas = [RUTA_PREDETERMINADA, RUTA_ALTERNATIVA]
        else:
            rutas = [Path(ruta)]
            if ruta_alternativa is not None:
                rutas.append(Path(ruta_alternativa))
        self.rutas = self._quitar_duplicados(rutas)
        self.ruta = self.rutas[0]
        self.origen_carga = None
        self.solo_sesion = False
        self.aviso_sesion_pendiente = False
        self.aviso_sesion_mostrado = False
        self.ultimo_error = None
        self.ultimo_guardado_ok = None
        self._valores_iniciales()
        self.cargar()

    @staticmethod
    def _quitar_duplicados(rutas):
        vistos = set()
        limpias = []
        for ruta in rutas:
            clave = os.path.normcase(os.path.abspath(str(ruta)))
            if clave in vistos:
                continue
            vistos.add(clave)
            limpias.append(Path(ruta))
        return limpias

    def _valores_iniciales(self):
        self.niveles_completados = [False] * NIVELES
        self.mejores_tiempos = [None] * NIVELES
        self.ajustes = dict(AJUSTES_INICIALES)

    @staticmethod
    def _log(mensaje):
        try:
            print(f"[Azoteas de León] {mensaje}", flush=True)
        except (OSError, UnicodeError):
            pass

    def cargar(self):
        """Carga el guardado válido más reciente de las rutas disponibles."""
        self._valores_iniciales()
        candidatos = []
        for orden, ruta in enumerate(self.rutas):
            try:
                datos = json.loads(ruta.read_text(encoding="utf-8"))
                if not isinstance(datos, dict):
                    continue
                mtime = ruta.stat().st_mtime
                marca = datos.get("guardado_en")
                if not isinstance(marca, (int, float)):
                    marca = mtime
                candidatos.append((float(marca), mtime, -orden, ruta, datos))
            except (OSError, ValueError, TypeError):
                continue

        if not candidatos:
            self.origen_carga = None
            self.ruta = self.rutas[0]
            self._log(f"Guardado: aún no hay archivo; ruta inicial {self.ruta}")
            return

        _, _, _, ruta, datos = max(
            candidatos, key=lambda candidato: (candidato[0], candidato[1], candidato[2]))
        self.origen_carga = ruta
        self.ruta = ruta
        self._aplicar_datos(datos)
        self._log(f"Guardado cargado desde: {self.ruta}")

    def _aplicar_datos(self, datos):
        completados = datos.get("niveles_completados", [])
        for i in range(NIVELES):
            self.niveles_completados[i] = (
                bool(completados[i]) if i < len(completados) else False
            )

        tiempos = datos.get("mejores_tiempos", [])
        for i in range(NIVELES):
            valor = tiempos[i] if i < len(tiempos) else None
            self.mejores_tiempos[i] = (
                float(valor) if isinstance(valor, (int, float)) else None
            )

        ajustes = datos.get("ajustes", {})
        for clave, defecto in AJUSTES_INICIALES.items():
            valor = ajustes.get(clave, defecto)
            if clave == "pantalla_completa":
                self.ajustes[clave] = bool(valor)
            else:
                try:
                    self.ajustes[clave] = max(0.0, min(1.0, float(valor)))
                except (TypeError, ValueError):
                    self.ajustes[clave] = defecto

    def _escribir_archivo(self, ruta, contenido):
        """Crea la carpeta y guarda de forma atómica.

        Puede lanzar PermissionError/OSError; guardar() decide si prueba la
        ruta alternativa o si la sesión queda sin disco. Este método es el
        punto que las pruebas sustituyen para simular un permiso denegado.
        """
        ruta = Path(ruta)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = ruta.with_suffix(ruta.suffix + ".tmp")
        try:
            with open(temporal, "w", encoding="utf-8", newline="\n") as archivo:
                archivo.write(contenido)
                archivo.flush()
                os.fsync(archivo.fileno())
            for intento in range(6):
                try:
                    os.replace(temporal, ruta)
                    return
                except PermissionError:
                    if intento == 5:
                        raise
                    time.sleep(0.025)
        finally:
            try:
                if temporal.exists():
                    temporal.unlink()
            except OSError:
                pass

    def guardar(self):
        """Intenta guardar en la ruta activa y luego en la otra.

        Nunca propaga el error de disco: si las dos fallan devuelve False y
        deja la partida disponible en memoria. Devuelve True si alguna ruta
        se escribió correctamente.
        """
        datos = {
            "version": 2,
            "niveles_completados": self.niveles_completados,
            "mejores_tiempos": self.mejores_tiempos,
            "ajustes": self.ajustes,
            "guardado_en": time.time(),
        }
        contenido = json.dumps(datos, ensure_ascii=False, indent=2)
        orden = [self.ruta] + [ruta for ruta in self.rutas if ruta != self.ruta]
        errores = []
        for ruta in orden:
            try:
                self._escribir_archivo(ruta, contenido)
            except OSError as exc:
                errores.append(f"{ruta}: {exc}")
                continue

            cambio = self.ruta != ruta
            self.ruta = ruta
            self.solo_sesion = False
            self.aviso_sesion_pendiente = False
            self.ultimo_error = None
            self.ultimo_guardado_ok = True
            sufijo = " (ruta alternativa)" if cambio else ""
            self._log(f"Guardado: {self.ruta}{sufijo}")
            return True

        self.solo_sesion = True
        self.ultimo_guardado_ok = False
        self.ultimo_error = "; ".join(errores) or "sin rutas disponibles"
        if not self.aviso_sesion_mostrado:
            self.aviso_sesion_pendiente = True
        self._log(
            "No se pudo guardar en disco; el progreso solo se conservará "
            f"durante esta sesión. Detalle: {self.ultimo_error}"
        )
        return False

    def completar(self, indice, tiempo=None):
        """Marca el nivel como completado e intenta guardar de inmediato.

        Devuelve True la primera vez y False si ya estaba completado. El
        estado en memoria cambia siempre; si no hay disco, la interfaz avisa.
        """
        if not 0 <= indice < NIVELES:
            raise IndexError("nivel fuera de rango")
        nuevo = not self.niveles_completados[indice]
        self.niveles_completados[indice] = True
        if isinstance(tiempo, (int, float)):
            anterior = self.mejores_tiempos[indice]
            if anterior is None or tiempo < anterior:
                self.mejores_tiempos[indice] = float(tiempo)
        self.guardar()
        return nuevo

    def consumir_aviso_sesion(self):
        """Devuelve True una sola vez si hubo un fallo total de guardado."""
        if self.aviso_sesion_pendiente:
            self.aviso_sesion_pendiente = False
            self.aviso_sesion_mostrado = True
            return True
        return False

    def etiqueta_guardado(self):
        if self.solo_sesion:
            return "GUARDADO: SOLO ESTA SESIÓN"
        if self.origen_carga is None and self.ultimo_guardado_ok is None:
            return f"GUARDADO: se intentará {self.ruta}"
        return f"GUARDADO: {self.ruta}"

    def esta_completado(self, indice):
        return bool(self.niveles_completados[indice])

    def desbloqueado(self, indice):
        if not 0 <= indice < NIVELES:
            return False
        return indice == 0 or self.niveles_completados[indice - 1]

    def progreso(self):
        return sum(1 for completado in self.niveles_completados if completado)

    def siguiente_pendiente(self):
        for indice, completado in enumerate(self.niveles_completados):
            if not completado:
                return indice
        return None

    def mejor_tiempo(self, indice):
        return self.mejores_tiempos[indice]

    def ajustar(self, clave, valor):
        if clave not in self.ajustes:
            raise KeyError(clave)
        if clave == "pantalla_completa":
            self.ajustes[clave] = bool(valor)
        else:
            self.ajustes[clave] = max(0.0, min(1.0, float(valor)))
        self.guardar()
