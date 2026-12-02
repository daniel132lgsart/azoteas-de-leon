# Azoteas de León

Videojuego escolar de plataformas lateral en pixel art, hecho con Python y
Pygame. **Un mundo, cinco niveles y una sola dificultad.**

![Menú principal](vista_menu.png)

## La campaña

Neli, la mensajera del barrio, cruza las azoteas hasta la última función de
cine. El 1-1 conserva su recorrido aprobado: dos caminos, seis engranes
opcionales, el viento, el banderín y el letrero **LEÓN**. Los niveles nuevos
añaden toldos móviles, ráfagas de viento, el guante de disparo, extractores, cables en cortocircuito y
el Centinela Chatarra.

| Nivel | Tema | Objetivo de recorrido |
|---|---|---|
| 1-1 | El letrero de León | Sin límite; conserva su nivel original |
| 1-2 | Los Andamios de la Obra | 40 s (35–45 s de recorrido) |
| 1-3 | Cables y Vendaval | 45 s (40–50 s de recorrido) |
| 1-4 | Luces de Marquesina | 50 s (45–55 s de recorrido) |
| 1-5 | La Última Función | 45 s antes de la arena |

Los objetivos de recorrido son suaves: muestran la referencia para un jugador
que avanza por la ruta principal, pero **no hacen fallar el nivel**. Solo el
El combate del Centinela no tiene límite de tiempo.

![Entrada de la obra y cajas «?» en 1-2](vista_nivel_1-2.png)

![La Última Función: arsenal y extractores](vista_nivel_1-5.png)

En el 1-1, al entregar la batería se encienden las letras y aparece la tarjeta
**¡ENTREGADO!** con **Continuar**, **Repetir** y **Menú**. El recorrido, el
banderín, los engranes, el letrero y el movimiento aprobado no se modificaron.

### 1-2: Los Andamios de la Obra

El nivel dura **35–45 s** en una pasada normal; el HUD muestra **40 s** como
objetivo único. Tiene cuatro tramos conectados:

1. **Entrada a la obra (6–8 s).** Azotea firme, cajas `?` que se golpean desde
   abajo y un dron de limpieza. La caja de la batería suelta la **Batería de
   Alta Carga**: Neli la persigue, la recoge y su mochila brilla. Con batería
   rompe tabiques y aguanta un golpe; al gastarla obtiene 1,5 s de
   invulnerabilidad. La otra caja deja un engrane opcional.
2. **Torre de andamios (12–15 s).** Tres alturas con toldos elevadores que no
   dejan de moverse. Hay que esperar el toldo, subir y saltar al descanso; la
   cámara vertical muestra el siguiente destino. Los robots compactadores se
   retraen con un pisotón; un **contacto nuevo** lanza la carcasa en sentido
   contrario a Neli, que rebota en el muro y puede volver. El banderín está en
   lo alto, sobre suelo estable y lejos de los enemigos.
3. **Pasillo de instalaciones (10–13 s).** Techo bajo, ductos que avisan con luz
   y lanzan chispas por ciclos, y un tabique agrietado. Con batería se rompe
   desde abajo y se llega a la **pasarela secreta** con tres engranes; sin
   batería el pasillo inferior sigue siendo completable. La pasarela desemboca
   en el inicio del descenso.
4. **Descenso de toldos (7–9 s).** Toldos pequeños escalonados, drones de
   inspección con una onda corta y visible, y la puerta iluminada. Se puede
   bajar toldo por toldo o usar un dron para alcanzar el engrane de la
   plataforma alta y saltarse un escalón.

La ruta inferior normal y la ruta de batería/pasarela terminan en la misma
puerta. El total de engranes del nivel es **5** y el resultado muestra la ruta
(`PASILLO` o `PASARELA`) y los engranes recogidos.

### 1-3: Cables y Vendaval

Nivel de acción en las alturas de León al atardecer. El HUD muestra **45 s** y
la ruta principal está pensada para **40–50 s**. El viento es la mecánica
central y se aplica también en el suelo:

1. **El refugio del tinaco (8–10 s).** Azotea amplia, dos tinacos y una caja
   `?` protegida. La primera ráfaga roja arrastra a Neli si está al descubierto;
   detrás del tinaco no hay empuje. La caja deja la Batería de Alta Carga.
2. **El puente de drones (12–14 s).** Tres drones de inspección en diagonal
   descendente sobre un hueco ancho. Se cruzan con tres pisotones encadenados;
   la cinta indica la pausa del viento. Al otro lado está el banderín y una
   chimenea de refugio.
3. **Las cornisas frágiles (11–14 s).** Nueve plataformas de madera sobre el
   vacío. Al aterrizar empieza una cuenta de **1,2 s**; la madera cruje y cae.
   Contacto lateral o desde abajo no la activa. La cuenta sigue si Neli salta y
   se congela con la pausa. Con viento en contra y una fila superior de engranes
   opcionales.
4. **El gran salto con viento a favor (9–12 s).** Cintas turquesas hacia la
   derecha, cornisa de carrera y abismo de 800 px. Dos drones sostienen el cruce;
   la puerta iluminada queda a la vista y completa el nivel.

![Cables y Vendaval, 1-3](vista_nivel_1-3.png)

**Cómo sentir el viento a mano:** en el primer tramo, suelta las teclas en
`x ≈ 450` (al descubierto) durante la ráfaga roja; Neli se desplaza a la
izquierda. Repite en `x ≈ 550`, detrás del primer tinaco (zona `500..650`); no
hay empuje. La primera ráfaga va de 3,4 s a 5,2 s. Salta por encima del tinaco y
volverás a sentirlo.

Los valores del viento están en `config_vendaval.py`:
`calma=2.4`, `aviso=1.0`, `rafaga=1.8`, `fuerza_suelo=950`,
`fuerza_aire=820`, `extra_suelo=150`, `extra_aire=200`, `frenado=700`.
Las cornisas usan `cuenta=1.2`.

### 1-4: Luces de Marquesina

La última subida antes del cine, de noche: neón, focos de marquesina y cables
entre azoteas. El HUD muestra **50 s** y la ruta está pensada para **45–55 s**
para una persona que lee las señales.

1. **Corredor de luces y carcasas (10–12 s).** Azotea recta con cajas `?` (una
   batería), un tabique rompible que abre un atajo opcional, un robot blindado y
   tres drones limpiadores. Se puede pisar al robot, lanzar su carcasa y barrer
   la fila, o esquivar por el otro lado.
2. **Cruce de toldos con vendaval (12–15 s).** Un toldo horizontal y otro
   vertical sobre el abismo, con un ducto de chispas entre ambos y cintas rojas
   de viento en contra. El banderín queda en una azotea segura, fuera del ducto.
3. **El laberinto de la marquesina (13–16 s).** Dos rutas que se reúnen: abajo,
   cornisas frágiles que caen 1,2 s después de pisarlas; arriba, más engranes y
   cables en cortocircuito. Ambas rutas se completan sin batería.
4. **Recta final al cine (10–12 s).** Escalera de toldos pequeños, drones
   voladores para esquivar o rebotar y una cinta turquesa de viento favorable
   para el salto largo. La entrada iluminada del cine cierra el nivel.

**Cables en cortocircuito.** Cada cable tiene dos terminales y un arco visible.
El ciclo dura **3,5 s**: **1,5 s apagado** (se cruza), **0,5 s de aviso** con
chispas en las terminales (todavía se cruza) y **1,5 s encendido** (el arco daña
solo el espacio que ocupa). La pausa congela el ciclo. Los tiempos están en
`config_marquesina.py`. Si Neli lleva la batería, el contacto la gasta y le da
1,5 s de invulnerabilidad; sin batería reaparece en el banderín.

![Luces de Marquesina, 1-4](vista_nivel_1-4.png)

![Tarjeta ¡ENTREGADO! del 1-1](vista_resultado_1-1.png)

En el 1-5 Neli abre la caja del **Guante ElÃ©ctrico de Disparo** y la de la BaterÃ­a de Alta Carga. Cada pulsaciÃ³n nueva de `E` lanza una chispa que rebota en el piso; solo puede haber dos activas. Las chispas apagan drones y cajas de extractores, y una chispa puede lanzar la carcasa de un blindado retraÃ­do. El recorrido combina cables en cortocircuito, cornisas frÃ¡giles, extractores que empujan y toldos mÃ³viles hasta el banderÃ­n de la arena. AllÃ­ empieza el combate; el 1-5 queda pendiente hasta la victoria.

## Controles

| Tecla | Acción |
|---|---|
| `←` `→` o `A` `D` | Mover y tomar carrera. |
| `Espacio` | Saltar. Un toque salta bajo; mantenerlo salta más alto. Bajo una caja `?` hay que mantenerlo para golpearla desde abajo. |
| `E` | Disparar la chispa del guante en 1-5 y en el combate. Cada chispa o pisotón del jefe cuenta una vez. |
| `R` | Volver al último banderín (en los niveles; no en el jefe). |
| `Esc` | Pausa. |
| `Enter` o `Espacio` | Confirmar en menús, ajustes y tarjetas. |
| `↑` `↓` / `←` `→` | Moverse en menús y ajustes. |

No hay botón separado para correr: mantén la dirección y Neli acelera.

En 1-2: golpea las cajas `?` desde abajo; persigue la batería; salta desde el
toldo elevador al descanso; pisa al dron o al robot para aplastarlo; al robot
retraído tócalo de nuevo para lanzar la carcasa; espera la luz de aviso del
ducto y cruza en calma; con batería salta bajo el tabique agrietado y mantén el
salto para entrar a la pasarela.

En 1-3: lee la cinta (roja izquierda = en contra, turquesa derecha = a favor) y
el HUD del viento; colócate a sotavento de tinacos y chimeneas; salta con
carrera para encadenar los drones; pisa las cornisas y salta de inmediato; en el
salto final corre en la ráfaga turquesa.

## Jefe final: el Centinela Chatarra

Robot gigante de seguridad industrial en una pasarela metÃ¡lica. Tiene **6 puntos de vida** y patrulla de lado a lado. Antes de cada ataque anuncia quÃ© va a hacer:

- Salto pesado: se eleva y deja pasar a Neli por debajo.
- Plasma bajo: se esquiva saltando.
- Plasma medio: se esquiva con la plataforma alta o con un salto ajustado.
- Al terminar la secuencia, enfrÃ­a motores 2 s y baja la antena: un pisotÃ³n sobre ella resta 1 punto y hace rebotar a Neli.

Cada chispa que acierta resta 1 punto; seis aciertos ganan. Con 3 puntos entra una sola vez en **fase 2**: la turbina empuja a Neli hacia el borde y lanza chatarra en arco, anunciando la rÃ¡faga. No hay lÃ­mite de 45 s. TambiÃ©n se puede ganar tocando la **palanca de corte** del extremo derecho, aunque el jefe conserve sus 6 puntos: la pasarela cede y el Centinela cae. Ambas victorias llaman una sola vez a `Juego.entrar_cierre_mundo()`.

Al perder, **Reintentar** devuelve a Neli al inicio de la arena con el guante, el jefe a 6 puntos, fase 1 y sin proyectiles. La pausa congela ataques, proyectiles y enfriamiento.

![El Centinela Chatarra en la arena](vista_jefe.png)

## Guardado y ajustes

La ruta principal es:

```
%APPDATA%\AzoteasDeLeon\guardado.json
```

Si Windows niega crear esa carpeta o escribir el archivo, el juego prueba la
ruta alternativa:

```
%LOCALAPPDATA%\AzoteasDeLeon\guardado.json
```

Los dos archivos se conservan. Al abrir el juego se leen ambos y se carga la
copia válida más reciente; así no se pierde el guardado nuevo por culpa de una
copia vieja que haya quedado en la otra ubicación.

Si las dos rutas fallan, la partida continúa en memoria y el juego muestra
**una sola vez** un aviso claro de que el progreso solo se conservará durante
esa sesión. El aviso no bloquea **Continuar** ni la partida.

El archivo guarda los cinco niveles completados, los mejores tiempos y los
ajustes de música, efectos y pantalla completa. La escritura es atómica y
reintenta si Windows bloquea el reemplazo durante unos milisegundos.

**Cómo ver la ruta usada en tu PC:**

- Al arrancar, la terminal muestra una línea:
  `[Azoteas de León] Guardado cargado desde: ...` o
  `[Azoteas de León] Guardado: ... (ruta alternativa)`.
- Al pie del menú principal aparece `GUARDADO: ...` con la ruta activa, o
  `GUARDADO: SOLO ESTA SESIÓN` si no hay disco disponible.
- En PowerShell también puedes comprobar los archivos:

```powershell
Get-Content "$env:APPDATA\AzoteasDeLeon\guardado.json" -ErrorAction SilentlyContinue
Get-Content "$env:LOCALAPPDATA\AzoteasDeLeon\guardado.json" -ErrorAction SilentlyContinue
```

El menú muestra cinco focos con el progreso (`0/5` a `5/5`). En la primera
partida ofrece **Jugar**, **Ajustes** y **Salir**. Cuando hay progreso aparece
**Continuar**; con 5/5 se puede repetir cualquier nivel desde **Niveles**.

Las pruebas automáticas usan carpetas temporales para las dos rutas, así que
no tocan el guardado real.

## Jugar en Windows

Abre PowerShell dentro de la carpeta del proyecto y ejecuta:

```powershell
.\.venv\Scripts\python.exe juego.py
```

Para abrir directamente el 1-2 real con todas sus colisiones, banderín y
puerta, usando un perfil temporal aislado (no toca el guardado real):

```powershell
.\.venv\Scripts\python.exe .\juego.py --probar-nivel 1-2
.\.venv\Scripts\python.exe .\juego.py --probar-nivel 1-3
.\.venv\Scripts\python.exe .\juego.py --probar-nivel 1-4
.\.venv\Scripts\python.exe .\juego.py --probar-nivel 1-5
.\.venv\Scripts\python.exe .\juego.py --probar-nivel 1-5 --desde-jefe
.\.venv\Scripts\python.exe .\juego.py --probar-ending
```

Si todavía no existe el entorno virtual:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe juego.py
```

Requiere Python 3.10 a 3.14. La versión final se probó con Python 3.14.7 en
Windows. La dependencia `pygame-ce` se instala con `pip` y se importa como
`pygame`.

Para comparar con el prototipo original de movimiento:

```powershell
.\.venv\Scripts\python.exe prototipo.py
```

## Pruebas automáticas

```powershell
.\.venv\Scripts\python.exe pruebas_nivel.py
.\.venv\Scripts\python.exe pruebas_campana.py
.\.venv\Scripts\python.exe pruebas_guardado.py
.\.venv\Scripts\python.exe pruebas_12.py
.\.venv\Scripts\python.exe pruebas_13.py
.\.venv\Scripts\python.exe pruebas_14.py
```

`pruebas_nivel.py` conserva las pruebas del 1-1: las dos rutas, el banderín,
los seis engranes, la caída al toldo de rescate y el letrero.

`pruebas_campana.py` comprueba:

- bots de humo de 1-2, 1-3, 1-4 y 1-5;
- guante, dos chispas mÃ¡ximo, caja y reactivaciÃ³n del extractor a los 3 s;
- Centinela: chispa real, pisotÃ³n en la antena, fase 2, palanca, derrota y reintento;
- 1-5 pendiente hasta vencer, guardado antes de esperar, cierre Ãºnico y 5/5;
- tarjeta **Â¡ENTREGADO!** del 1-1.

`pruebas_12.py` comprueba la ruta inferior completa con controles reales, la
caja de batería, la rotura del tabique, la pasarela secreta, la carcasa del
robot, el banderín y la cámara vertical, el resultado con extras y la
transición 1-1 → 1-2 → 1-3 con perfil temporal.

`pruebas_13.py` comprueba el viento expuesto/refugio, el salto en calma frente
al favorable, las cornisas frágiles, las cadenas de drones del puente y del
salto final, y la transición 1-2 → 1-3 → 1-4 con perfil temporal. El bot de
`pruebas_campana.py` para 1-3 es solo un humo de puerta; la ruta completa se
valida jugando.

`pruebas_14.py` comprueba el ciclo de 3,5 s de los cables, que el aviso y el
apagado sean seguros, que el encendido dañe solo en el arco, la batería y la
invulnerabilidad, la reaparición en el banderín, el dibujo del 1-4 y la
transición 1-3 → 1-4 → 1-5. El bot de 1-4 de `pruebas_campana.py` también es un
humo de puerta; las dos rutas completas se validan jugando.

`pruebas_guardado.py` simula un `PermissionError` en la carpeta primaria y
comprueba el flujo completo: terminar 1-1, ver **¡ENTREGADO!**, pulsar
**Continuar**, jugar 1-2, reabrir el juego y encontrar **1/5** en la ruta
alternativa. También comprueba que una copia vieja de la primaria no pisa la
copia nueva, y que si fallan las dos rutas aparece un único aviso de sesión.

Tiempos medidos por los bots de ruta:

| Nivel | Bot | Objetivo |
|---|---:|---:|
| 1-2 | 40.27 s | 40 s (rango 35–45 s) |
| 1-3 | humo de puerta 0.02 s | 45 s |
| 1-4 | humo de puerta 0.02 s | 50 s |
| 1-5 | humo de arena 0.02 s | 45 s |

Los bots son una referencia de ruta; un primer recorrido humano suele tardar
más por la lectura de cintas, toldos y ventanas.

Tiempos medidos en 1-2 por tramos con el bot de ruta inferior: entrada ≈ 6,1 s,
torre ≈ 19,5 s, pasillo ≈ 11,7 s y descenso directo ≈ 2,9 s. El descenso con
los toldos, que es la ruta humana prevista, añade los 7–9 s del tramo 4. La
ruta de la pasarela se prueba desde el pasillo con la batería y termina en la
puerta en 6,4 s, con 3 engranes.

## Cierre del Mundo 1

Al vencer al Centinela se guarda el 1-5 y se abre la cinemÃ¡tica:

1. Fanfarria original de 8 bits y caminata automÃ¡tica de Neli hacia la derecha, sin controles, con la cÃ¡mara fija.
2. Fundido a negro de 1,5 s.
3. Postal alta de LeÃ³n: paneo de 4,5 s desde el cielo y los globos hasta el Arco de la Calzada, el Templo Expiatorio, la azotea y los personajes.
4. CrÃ©ditos progresivos con la melodÃ­a de cierre en bucle.

![CrÃ©ditos y postal de LeÃ³n](vista_cierre.png)

Durante el paneo, una pulsaciÃ³n nueva de `Enter` o `Espacio` termina el paneo y muestra todos los crÃ©ditos. Mantenerla no sale. Una segunda pulsaciÃ³n nueva, despuÃ©s de soltarla, vuelve al menÃº y detiene la melodÃ­a. `E` se ignora y una tecla sostenida desde el combate no salta la cinemÃ¡tica. El guardado se escribe antes de la fanfarria: si cierras durante la cinemÃ¡tica, al volver el menÃº ya muestra **5/5**.

```powershell
.\.venv\Scripts\python.exe .\juego.py --probar-ending
```

## Archivos del proyecto

- `juego.py`: aplicación, escena activa, pantalla completa, audio y cierre.
- `escenas.py`: menú, selector, ajustes, controles, partidas, jefe y
  `CierreMundo`.
- `nivel.py`, `movimiento.py`, `arte.py`: el 1-1 original, congelado.
- `campana.py`: metadatos de los cinco niveles y objetivos.
- `campana_nivel.py`: motor de 1-2 a 1-5: viento, cornisas, cables, extractores, chispas, guante, banderines, metas y cámara vertical.
- `campana_mecanicas.py`: cajas, batería, engranes, drones, robots, cornisas frágiles, cables, chispas y extractores.
- `niveles_campana.py`: construcción geométrica de cada nivel nuevo.
- `campana_arte.py`: arte de los temas nuevos, HUD, menús, jefe y cierre.
- `campana_arte_obra.py`: arte específico de Los Andamios de la Obra.
- `campana_arte_vendaval.py`: arte específico de Cables y Vendaval.
- `campana_arte_marquesina.py`: arte nocturno de Luces de Marquesina.
- `campana_arte_funcion.py`: arte de La Última Función.
- `campana_arte_centinela.py`: Centinela Chatarra y su arena.
- `config_vendaval.py`, `config_marquesina.py`: valores ajustables de viento/cornisas y cables.
- `jefe.py`: combate del Centinela Chatarra.
- `guardado.py`: JSON local, progreso, mejores tiempos, ajustes y fallback
  entre `%APPDATA%` y `%LOCALAPPDATA%`.
- `audio.py`: música y efectos sintetizados; pista de jefe y efectos nuevos.
- `pruebas_nivel.py`: regresión del 1-1.
- `pruebas_campana.py`: pruebas de la campaña con guardado temporal.
- `pruebas_12.py` y `bots_12.py`: pruebas y bots de ruta de 1-2.
- `pruebas_13.py`: pruebas de mecánicas de 1-3.
- `pruebas_14.py`: pruebas de cables y transición de 1-4.
- `pruebas_guardado.py`: prueba del fallback de guardado y del aviso de sesión.
- `prototipo.py`: versión anterior de movimiento, conservada.
- `requirements.txt`, `.gitignore` y capturas `vista_*.png`.

## Créditos y transparencia

Proyecto escolar de Daniel. El uso de IA fue autorizado para este proyecto.
La versión final fue probada por el estudiante antes de la entrega.

Todo el arte y el sonido se generan con el código; no se descargaron recursos
de terceros. El prototipo y el juego completo están en el mismo repositorio.
