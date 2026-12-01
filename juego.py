r"""
AZOTEAS DE LEÓN — juego completo
================================

Ejecutar desde la terminal de VS Code:
    .\.venv\Scripts\python.exe juego.py

Controles:
    ← → o A D   mover (mantén para correr)
    ESPACIO     saltar (toque bajo, mantener alto)
    R           volver al último banderín
    ESC         pausa (y salir en la pantalla final)

El prototipo de movimiento sigue disponible en prototipo.py.
"""

import pygame

import arte
import audio
import nivel

ANCHO = nivel.ANCHO
ALTO = nivel.ALTO
FPS = 60


def main():
    pygame.mixer.pre_init(audio.FRECUENCIA_MUESTREO, -16, 1, 512)
    pygame.init()
    pygame.display.set_caption("Azoteas de León")
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    reloj = pygame.time.Clock()

    arte.iniciar_fuentes()
    sonido = audio.crear_audio()
    mundo = nivel.Mundo()
    sonido.iniciar_musica()

    pausa = False
    corriendo = True

    while corriendo:
        dt = min(reloj.tick(FPS) / 1000.0, 1.0 / 30.0)
        if dt <= 0:
            dt = 1.0 / 60.0

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    if mundo.estado == "fin":
                        corriendo = False
                    else:
                        pausa = not pausa
                        if pausa:
                            sonido.pausar()
                        else:
                            sonido.reanudar()
                elif evento.key == pygame.K_r:
                    if mundo.estado == "fin" and not pausa:
                        mundo = nivel.Mundo()
                        sonido.reiniciar()
                        pausa = False
                    elif mundo.estado == "jugando":
                        if pausa:
                            pausa = False
                            sonido.reanudar()
                        mundo.reaparecer()
                        sonido.evento("reaparecer")
                elif evento.key == pygame.K_SPACE and not pausa:
                    mundo.presionar_salto()

        if not pausa:
            teclas = pygame.key.get_pressed()
            direccion = 0
            if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
                direccion -= 1
            if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                direccion += 1

            mundo.actualizar(dt, direccion, teclas[pygame.K_SPACE])
            for nombre_evento in mundo.eventos():
                sonido.evento(nombre_evento)

        arte.dibujar(pantalla, mundo, pausa)
        pygame.display.flip()

    sonido.detener_musica()
    pygame.quit()


if __name__ == "__main__":
    main()
