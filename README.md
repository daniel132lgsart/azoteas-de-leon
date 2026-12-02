# Azoteas de León

**Autor:** [COMPLETAR: nombre completo, materia, profesor y fecha de entrega]
**Repositorio:** https://github.com/daniel132lgsart/azoteas-de-leon

![Menú principal](vista_menu.png)

## Resumen

Este README es la entrega del proyecto: un videojuego de plataformas 2D en pixel art, hecho en Python con `pygame-ce`. Neli, la mensajera, cruza las azoteas de León hasta la última función del cine. El juego tiene cinco niveles, un jefe final llamado el Centinela Chatarra, una cinemática de cierre, guardado local y pruebas automáticas.

El código quedó en 28 archivos `.py` y 9,483 líneas, contando las pruebas. El arte y el sonido no se descargaron de ningún lado: se dibujan y se sintetizan con el propio código.

Más abajo están el problema del que partimos, los objetivos, la solución con capturas, las conclusiones y los pasos para ejecutarlo en otra computadora.

## Introducción: problema

[COMPLETAR: describir el problema o la necesidad que pedía el enunciado del proyecto final. No lo escribo porque no aparece ni en el README ni en los archivos del repositorio.]

Lo que sí sabemos es de dónde partimos. Empezamos con un prototipo de movimiento en `prototipo.py` y con un primer nivel, el 1-1. La idea era llegar a un juego completo y no quedarnos en una demo de un solo nivel. También queríamos que se pudiera jugar sin conexión y sin recursos externos.

## Introducción: objetivos

**Objetivo general:** construir un videojuego de plataformas jugable de principio a fin, en Python, con varios niveles, un jefe final y progreso guardado.

**Objetivos particulares:**

- Hacer un movimiento de personaje con carrera y salto de altura variable: un toque salta bajo y mantenerlo salta más alto.
- Construir cinco niveles con mecánicas distintas: toldos móviles, viento, cornisas que caen, cables en cortocircuito, extractores y un guante que dispara chispas.
- Hacer un jefe final con puntos de vida, dos fases y ataques anunciados.
- Guardar el progreso, los mejores tiempos y los ajustes en un archivo local, con una ruta alternativa si falla el disco.
- Escribir pruebas automáticas para comprobar que los niveles se pueden terminar y que el guardado funciona.
- Generar el arte y el sonido con código, sin recursos de terceros.

[COMPLETAR: contrastar estos objetivos con los que pedía el enunciado de la materia.]

## Solución y evidencia

### Cómo está organizado el código

Tratamos de separar las cosas para no tener todo en un solo archivo, aunque `campana_arte.py` y `campana_nivel.py` terminaron bastante grandes (unos 47 KB y 40 KB). Los archivos principales son estos:

| Archivo | Para qué sirve |
|---|---|
| `juego.py` | Arranca la aplicación, maneja la escena activa, la pantalla completa y el audio. |
| `escenas.py` | Menú, selector de niveles, ajustes, controles, partidas, jefe y cierre. |
| `nivel.py`, `movimiento.py`, `arte.py` | El nivel 1-1 y su movimiento; conserva el recorrido que ya estaba aprobado. |
| `campana.py` | Datos de los cinco niveles y sus tiempos objetivo. |
| `campana_nivel.py` | Motor de los niveles 1-2 a 1-5: viento, cornisas, cables, extractores, chispas y cámara vertical. |
| `campana_mecanicas.py` | Cajas, batería, engranes, drones, robots, cables y extractores. |
| `niveles_campana.py` | Construcción de cada nivel nuevo. |
| `jefe.py` | Combate del Centinela Chatarra. |
| `guardado.py` | Guardado en JSON y ruta alternativa. |
| `audio.py` | Música y efectos sintetizados. |
| `campana_arte*.py` | Arte de cada tema, HUD, jefe y cierre. |
| `config_vendaval.py`, `config_marquesina.py` | Valores ajustables del viento, las cornisas y los cables. |
| `pruebas_*.py`, `bots_12.py` | Pruebas automáticas y un bot que recorre el 1-2. |

### Los niveles

| Nivel | Tema | Tiempo objetivo |
|---|---|---|
| 1-1 | El letrero de León | Sin límite |
| 1-2 | Los Andamios de la Obra | 40 s |
| 1-3 | Cables y Vendaval | 45 s |
| 1-4 | Luces de Marquesina | 50 s |
| 1-5 | La Última Función | 45 s antes de la arena del jefe |

Los tiempos son una referencia suave. No hacen perder el nivel. El combate contra el Centinela tampoco tiene límite.

![Entrada de la obra en el 1-2](vista_nivel_1-2.png)

### 1-2: Los Andamios de la Obra

La ruta normal dura entre 35 y 45 segundos. Tiene toldos móviles, cajas `?`, una batería que rompe tabiques, robots que se retraen y una pasarela secreta. El nivel tiene 5 engranes. La ruta normal y la ruta de la pasarela terminan en la misma puerta.

El bot del 1-2 sí recorre la ruta completa. Las demás pruebas de ruta son de humo, no bots completos.

### 1-3: Cables y Vendaval

Aquí el viento es la mecánica central. Las cintas rojas apuntan a la izquierda y las turquesas a la derecha; la inclinación y el HUD ayudan a leerlas sin depender solo del color.

El tramo de las cornisas cambió durante el desarrollo. Ahora tiene **ocho cornisas frágiles** que caen 1,2 segundos después de pisarlas y **una plataforma metálica fija** en `x=3980–4120`, justo antes de la cornisa de `x=4130`. Esa placa sirve de descanso y no se cae. Las demás cornisas conservan su cuenta de 1,2 s.

![Cables y Vendaval, 1-3](vista_nivel_1-3.png)

### 1-4: Luces de Marquesina

Es la subida antes del cine. Hay cables en cortocircuito, cajas, un tabique opcional, un robot blindado, tres drones limpiadores y dos rutas que se juntan: abajo con cornisas frágiles, arriba con más engranes y cables. El banderín está en una azotea segura.

El cable en cortocircuito dura 3,5 segundos: 1,5 apagado, 0,5 de aviso y 1,5 encendido. El aviso no hace daño; el encendido sí.

![Luces de Marquesina, 1-4](vista_nivel_1-4.png)

### 1-5: La Última Función

Neli recoge el Guante Eléctrico de Disparo y la Batería de Alta Carga. Cada pulsación nueva de `E` lanza una chispa que rebota en el piso. Solo puede haber dos chispas activas. Las chispas apagan drones y cajas de extractores, y una chispa puede lanzar la carcasa de un blindado retraído.

El recorrido combina cables, cornisas frágiles, extractores que empujan y toldos móviles hasta el banderín de la arena. Los extractores se apagan 3 segundos cuando una chispa acierta su caja. Al llegar a la arena empieza el combate; el 1-5 queda pendiente hasta vencer al Centinela.

![La Última Función, 1-5](vista_nivel_1-5.png)

### El jefe final

El Centinela Chatarra tiene 6 puntos de vida y avisa antes de atacar: salto pesado, plasma bajo y plasma medio. Cuando se enfría, un pisotón en la antena le quita un punto. Cada chispa que acierta también resta uno. Al llegar a 3 puntos entra una sola vez en una segunda fase, con turbina y chatarra en arco.

También se puede ganar tocando la palanca de corte del extremo derecho de la arena. Esa victoria funciona incluso si el jefe conserva los 6 puntos. Las dos victorias llaman una sola vez a `Juego.entrar_cierre_mundo()`.

![El Centinela Chatarra](vista_jefe.png)

### Decisiones técnicas

- Usamos `pygame-ce==2.5.8`, que se importa como `pygame`. [COMPLETAR: por qué elegimos pygame-ce y no otra librería.]
- El 1-1 conserva el recorrido que ya estaba aprobado. Los niveles nuevos usan otro motor (`campana_nivel.py`) para no romper lo que ya funcionaba.
- Los tiempos de los niveles no hacen perder; solo muestran una referencia.
- El arte se dibuja con Pygame y el audio se sintetiza en `audio.py`.
- El guardado usa `%APPDATA%\AzoteasDeLeon\guardado.json` y, si falla, `%LOCALAPPDATA%`. Al abrir, se leen las dos copias y se queda la válida más reciente.
- Las pruebas usan carpetas temporales y no tocan el guardado real.

### Resultados

Corrí las seis suites en Windows con Python 3.14.7. Todas terminaron sin fallos:

| Suite | Resultado |
|---|---|
| `pruebas_nivel.py` | Todas las pruebas pasaron. |
| `pruebas_campana.py` | Todas las pruebas de campaña pasaron. |
| `pruebas_guardado.py` | Todas las pruebas de guardado pasaron. |
| `pruebas_12.py` | Todo OK. |
| `pruebas_13.py` | Todo OK. |
| `pruebas_14.py` | Todo OK. |

Los tiempos de los bots son estos:

| Nivel | Resultado del bot | Objetivo |
|---|---:|---:|
| 1-2 | 40.27 s | 40 s (rango 35–45 s) |
| 1-3 | 0.02 s (humo de puerta) | 45 s |
| 1-4 | 0.02 s (humo de puerta) | 50 s |
| 1-5 | 0.02 s (humo de arena) | 45 s |

Solo el 1-2 tiene un bot que recorre el nivel completo. En el 1-3, 1-4 y 1-5 la ruta completa la validamos jugando. Un primer recorrido humano tarda más que el bot, sobre todo por leer las cintas de viento y los toldos.

Las capturas las dejamos en el repositorio:

![Tarjeta ¡ENTREGADO! del 1-1](vista_resultado_1-1.png)

![Créditos y postal de León](vista_cierre.png)

**Enlace al repositorio:** https://github.com/daniel132lgsart/azoteas-de-leon

### Limitaciones

- Solo lo probamos en Windows, con Python 3.14.7. No revisamos Linux ni macOS.
- Las rutas completas del 1-3, 1-4 y 1-5 no tienen prueba automática de entrada a puerta; dependen de nuestras partidas a mano.
- [COMPLETAR: otras cosas que no implementamos o que sabemos que fallan.]

### Uso de IA

El uso de IA fue autorizado para el proyecto. [COMPLETAR: en qué partes se usó y qué hicimos nosotros.] La versión final la revisamos y probamos nosotros antes de entregarla.

## Conclusiones

### Conclusiones generales

Terminamos un juego que se puede abrir, jugar de principio a fin, vencer al jefe, ver el cierre y volver a abrirlo con el progreso guardado. Crecimos más de lo que pensábamos: acabamos con 28 archivos `.py` y 9,483 líneas, contando las pruebas. Lo más difícil fue mantener el orden cuando cada nivel traía mecánicas nuevas. [COMPLETAR: qué fue lo más difícil para ti y qué aprendiste de Python o de programación.]

### Conclusiones particulares

- El movimiento con carrera y salto variable quedó funcionando y lo usan todos los niveles.
- El 1-2 es el único nivel con un bot de ruta completa. Dio 40.27 s, dentro del rango de 35–45 s que nos propusimos.
- El guardado aguanta que falle una de las dos carpetas: hay una prueba que simula un error de permisos y comprueba que el progreso se recupera.
- El arte y el sonido salieron del código, sin recursos externos.
- Nos faltó probar con bots las rutas completas del 1-3, 1-4 y 1-5. También nos faltó revisar otros sistemas operativos. [COMPLETAR: qué mejorarías si tuvieras más tiempo.]

## Reproducibilidad

Lo probamos en **Windows con PowerShell**. La versión con la que trabajamos fue **Python 3.14.7** con **`pygame-ce==2.5.8`**. No probamos versiones anteriores de Python ni otros sistemas operativos.

**1. Clonar el repositorio**

```powershell
git clone https://github.com/daniel132lgsart/azoteas-de-leon.git
cd azoteas-de-leon
```

**2. Crear el entorno virtual e instalar**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**3. Jugar**

```powershell
.\.venv\Scripts\python.exe .\juego.py
```

### Controles

| Tecla | Acción |
|---|---|
| `←` `→` o `A` `D` | Mover y tomar carrera |
| `Espacio` | Saltar; mantenerlo salta más alto |
| `E` | Disparar la chispa del guante en 1-5 y en el jefe |
| `R` | Volver al último banderín |
| `Esc` | Pausa |
| `Enter` o `Espacio` | Confirmar en menús |

### Abrir un nivel directo

Estos comandos usan un perfil temporal y no tocan el guardado real:

```powershell
.\.venv\Scripts\python.exe .\juego.py --probar-nivel 1-2
.\.venv\Scripts\python.exe .\juego.py --probar-nivel 1-5 --desde-jefe
.\.venv\Scripts\python.exe .\juego.py --probar-ending
```

Funciona igual con `1-3`, `1-4` y `1-5`.

### Correr las pruebas automáticas

```powershell
.\.venv\Scripts\python.exe -B .\pruebas_nivel.py
.\.venv\Scripts\python.exe -B .\pruebas_campana.py
.\.venv\Scripts\python.exe -B .\pruebas_guardado.py
.\.venv\Scripts\python.exe -B .\pruebas_12.py
.\.venv\Scripts\python.exe -B .\pruebas_13.py
.\.venv\Scripts\python.exe -B .\pruebas_14.py
```

[COMPLETAR: si probaste en Linux o macOS, agrega los comandos equivalentes. Nosotros solo documentamos Windows.]
