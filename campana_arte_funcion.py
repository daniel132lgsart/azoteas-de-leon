"""Arte del recorrido 1-5 «La Última Función»."""

import pygame

import arte
import campana_arte as base
import campana_arte_marquesina as marq
import campana_arte_obra as obra
import campana_arte_vendaval as vend

ANCHO = base.ANCHO
ALTO = base.ALTO
CIAN = (92, 226, 236)
NEON = (255, 196, 86)
ROJO = (228, 80, 70)
CREMA = (246, 228, 194)


def _txt(p, t, x, y, c, tam=12, negrita=False, anclaje="topleft"):
    base._texto(p, t, x, y, c, tam, negrita, anclaje)


def _panel(p, r, alpha=225, borde=None):
    base._panel(p, r, alpha, borde or NEON)


def _extractor(p, ext, cx):
    x = ext.rect.centerx - cx
    if not (-100 < x < ANCHO + 100):
        return
    y = ext.rect.bottom
    pygame.draw.rect(p, (40, 34, 40), (x - 34, y - ext.rect.height, 68, ext.rect.height))
    pygame.draw.circle(p, (66, 68, 78), (x, y - 40), 26)
    color = (100, 210, 232) if ext.activo else (84, 80, 90)
    for i in range(4):
        a = (i * 90) + (ext.tiempo * 260 if ext.activo else 0)
        pygame.draw.line(p, color, (x, y - 40),
                         (x + __import__("math").cos(__import__("math").radians(a)) * 22,
                          y - 40 + __import__("math").sin(__import__("math").radians(a)) * 22), 5)
    pygame.draw.circle(p, (36, 30, 34), (x, y - 40), 7)
    # Caja visible.
    c = ext.caja
    cx2 = c.x - cx
    pygame.draw.rect(p, (38, 28, 30), (cx2 - 2, c.y - 2, c.w + 4, c.h + 4))
    pygame.draw.rect(p, (176, 144, 92) if ext.activo else (88, 82, 88), (cx2, c.y, c.w, c.h))
    pygame.draw.rect(p, (60, 48, 44), (cx2 + 4, c.y + 4, c.w - 8, c.h - 8))
    _txt(p, "CAJA", cx2 + c.w // 2, c.y + 8, CREMA, 7, True, "centro_arriba")
    luz = ROJO if ext.activo else CIAN
    pygame.draw.circle(p, luz, (c.centerx - cx, c.y - 12), 4)
    if ext.apagado > 0:
        _txt(p, f"{ext.apagado:.1f}s", x, y - 92, CIAN, 9, True, "centro_arriba")
    else:
        _txt(p, "EXTRACTOR", x, y - 92, ROJO, 9, True, "centro_arriba")


def _chispa(p, c, cx):
    if not c.activa:
        return
    x = c.rect.centerx - cx
    if not (-20 < x < ANCHO + 20):
        return
    pygame.draw.circle(p, CIAN, (x, c.rect.centery), 7)
    pygame.draw.circle(p, (250, 255, 240), (x, c.rect.centery), 3)
    for i in range(4):
        a = i * 1.6 + c.vida * 9
        pygame.draw.line(p, CIAN, (x, c.rect.centery),
                         (x + __import__("math").cos(a) * 12,
                          c.rect.centery + __import__("math").sin(a) * 12), 1)


def _hud(p, mundo):
    _panel(p, (14, 12, 392, 72), 228)
    _txt(p, "1-5 · LA ÚLTIMA FUNCIÓN", 26, 19, NEON, 13, True)
    _txt(p, f"OBJETIVO {mundo.definicion.objetivo:.0f} s", 26, 38, CREMA, 11)
    _txt(p, "GUANTE ELÉCTRICO" if mundo.tiene_guante else "SIN GUANTE", 26, 55,
         CIAN if mundo.tiene_guante else (184, 168, 154), 10, True)
    _txt(p, f"CHISPAS {sum(1 for c in mundo.chispas if c.activa)}/2", 190, 55, NEON, 10, True)
    if mundo.tiene_bateria:
        _txt(p, "BATERÍA", 330, 55, (130, 228, 178), 9, True)
    _panel(p, (774, 12, 172, 70), 228)
    _txt(p, "TIEMPO", 860, 19, CREMA, 11, False, "centro_arriba")
    _txt(p, f"{mundo.tiempo:05.1f}", 860, 32, NEON, 20, True, "centro_arriba")
    _txt(p, "/ 45 s", 860, 56, (206, 190, 180), 10, False, "centro_arriba")
    if mundo.mensajes:
        texto = mundo.mensajes[-1]["texto"]
        ancho = max(220, base.arte.fuente("chica").size(texto)[0] + 36)
        _panel(p, (ANCHO // 2 - ancho // 2, 128, ancho, 24), 220, CIAN)
        _txt(p, texto, ANCHO // 2, 132, CREMA, 11, False, "centro_arriba")


def dibujar_nivel_funcion(pantalla, mundo):
    cx = round(mundo.cam_x)
    marq._fondo(pantalla, mundo)
    for suelo in mundo.suelos:
        if getattr(suelo, "estado", None) is not None:
            continue
        marq._marquesina(pantalla, suelo, cx, mundo)
    for movil in mundo.moviles:
        marq._toldo(pantalla, movil, cx, mundo)
    for cornisa in mundo.cornisas:
        vend._cornisa(pantalla, cornisa, cx, mundo)
    for cable in mundo.cables:
        marq._cable(pantalla, cable, cx, mundo)
    for caja in mundo.cajas:
        vend._caja(pantalla, caja, cx)
    for bateria in mundo.baterias:
        vend._bateria(pantalla, bateria, cx)
    for extractor in mundo.extractores:
        _extractor(pantalla, extractor, cx)
    for enemigo in mundo.enemigos:
        if enemigo.tipo == "inspeccion":
            vend._dron(pantalla, enemigo, cx)
        elif enemigo.tipo == "limpieza":
            obra._dron_limpieza(pantalla, enemigo, cx, 0)
        elif enemigo.tipo == "robot":
            obra._robot(pantalla, enemigo, cx, 0)
    for chispa in mundo.chispas:
        _chispa(pantalla, chispa, cx)
    for banderin in mundo.banderines:
        vend._banderin(pantalla, banderin, cx)
    if mundo.meta is not None:
        marq._cine(pantalla, mundo.meta, cx)
    for signo in mundo.definicion.decoracion:
        x = signo.get("x", 0) - cx
        if -160 < x < ANCHO + 160:
            _txt(pantalla, signo.get("texto", ""), x, signo.get("y", 300),
                 NEON if signo.get("tipo") == "sign" else CIAN,
                 11 if signo.get("tipo") == "sign" else 17, True, "centro_arriba")
    arte.dibujar_jugador(pantalla, mundo, cx)
    vend._particulas(pantalla, mundo, cx)
    _hud(pantalla, mundo)
