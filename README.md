# Azoteas de León

Videojuego escolar de plataformas lateral en 8 bits, hecho con Python y Pygame.

![Inicio de la partida](vista_juego_inicio.png)

![Letrero encendido](vista_juego_letrero.png)

## Objetivo

Neli, la mensajera del barrio, debe cruzar las azoteas y llevar una batería
hasta el letrero **LEÓN** antes de la noche de cine. El nivel tiene dos caminos
que se vuelven a juntar:

- **Pasarela:** el camino seguro, con Don Chuy y Frijol.
- **Toldos:** el camino alto, con viento, palomas y 6 engranes opcionales.

Cada engrane enciende un foco extra del letrero, pero el nivel se puede
terminar con **cero engranes**. Al entregar la batería se encienden las letras,
se detiene el tiempo y aparece la pantalla final con el tiempo, los engranes y
la opción de volver a jugar.

## Controles

| Tecla | Acción |
|---|---|
| `←` `→` o `A` `D` | Mover. Mantén la dirección para correr. |
| `Espacio` | Saltar. Un toque hace un salto bajo; mantenerlo hace un salto más alto. |
| `R` | Volver al último banderín. En la pantalla final, jugar otra vez. |
| `Esc` | Pausa. En la pantalla final, salir. |

Para tomar carrera no hay un botón aparte: mantén la dirección y Neli acelera.
El primer hueco tiene un toldo de rescate; el banderín de antes del segundo
hueco sirve para reintentarlo.

## Descargar y jugar en Windows

1. Descarga el proyecto desde el repositorio privado (**Code → Download ZIP**) y
   descomprímelo. Si prefieres usar Git:
   ```powershell
   git clone https://github.com/daniel132lgsart/azoteas-de-leon.git
   ```
2. Abre PowerShell dentro de la carpeta. Por ejemplo, si descomprimiste el ZIP
   en Descargas:
   ```powershell
   cd "$env:USERPROFILE\Downloads\azoteas-de-leon-main"
   ```
   Cambia el nombre de la carpeta si se llama distinto.
3. Crea el entorno virtual, instala las dependencias y abre el juego:
   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe juego.py
   ```
   Si `py` no está disponible, usa `python` en lugar de `py -3`.
4. Para ejecutar las pruebas automáticas del nivel:
   ```powershell
   .\.venv\Scripts\python.exe pruebas_nivel.py
   ```
5. Para comparar con el primer prototipo de movimiento:
   ```powershell
   .\.venv\Scripts\python.exe prototipo.py
   ```

Requiere Python 3.10 a 3.14; la versión final se probó con Python 3.14.7 en
Windows. La dependencia `pygame-ce` se instala con `pip` y se importa como
`pygame`.

## Archivos del proyecto

- `juego.py`: abre el juego y controla el bucle principal.
- `nivel.py`: recorrido, cámara, banderín, engranes, letrero y reglas.
- `movimiento.py`: el movimiento de Neli, compartido con el prototipo.
- `arte.py`: dibujo del escenario y los personajes, sin imágenes externas.
- `audio.py`: música y efectos generados en el código, sin archivos de audio.
- `pruebas_nivel.py`: pruebas automáticas de las dos rutas, el banderín, los
  engranes, la caída a la pasarela y el reinicio.
- `prototipo.py`: versión anterior, conservada para comparar el movimiento.
- `requirements.txt` y `.gitignore`.

## Créditos y transparencia

Proyecto escolar de Daniel. El uso de IA fue autorizado para este proyecto.
La versión final fue probada por el estudiante antes de la entrega.

Todo el arte y el sonido se generan con el código; no se descargaron recursos
de terceros. El prototipo y el juego completo están en el mismo repositorio.
