# Cómo funciona

*(English: [HOW-IT-WORKS.md](HOW-IT-WORKS.md))*

## Qué cambia una versión UWP y qué no

El juego en sí no se toca: la decompilación sigue haciendo lo que hace, y cada línea que añade esta
receta va bajo `#ifdef SM_UWP`. Lo que cambia es todo lo de alrededor, porque una app empaquetada
en una consola vive con unas reglas que una compilación de escritorio nunca se encuentra:

- **No arranca por `main()`.** El proceso empieza en `CoreApplication`. SDL2 trae el cascarón para
  eso (`SDL_winrt_main_NonXAML.cpp`), y el parche engancha ahí el arranque del juego.
- **No puede escribir junto a su ejecutable.** Un paquete instalado es de solo lectura, así que la
  carpeta de datos pasa al `LocalState` de la app. Por eso también hay que subir ahí los datos del
  juego a mano una vez (`docs/INSTALL.es.md` apartado 5).
- **Partes del host de escritorio simplemente no existen.** El mezclador de volumen del sistema es
  COM solo de escritorio: se compila fuera y manda el volumen de la consola.
- **El mando viene de otro sitio.** `uwpfunc.cpp` lo lee por `Windows.Gaming.Input`.

## Volver de Home

Una consola en modo desarrollador no suspende el juego cuando pulsas el botón Xbox: lo **termina**, y el aviso que da no
deja tiempo a guardar. El proyecto ya sabe guardar su estado entero y cargarlo al arrancar, así que lo que añade el parche
es guardarlo cada diez segundos, con el cuadro ya completo: bastante a menudo para perder poco y no tanto como para
castigar el disco.

Un estado solo le vale a la compilación que lo escribió. A su lado va una marca con la ruta del ejecutable, que en una
consola lleva la versión del paquete, y un estado con otra marca se descarta: después de actualizar, el juego empieza por
el principio, con la partida del propio cartucho intacta.

## SDL2 hay que compilarlo, no descargarlo

Este es el paso que pilla a todo el mundo. Los binarios de escritorio de SDL2 no se pueden usar
dentro de un AppContainer: importan bibliotecas que no están y les falta el backend de vídeo de
WinRT. Así que el 2.26.3 va **en código fuente** dentro de la copia y se compila con el proyecto. Su
archivo de proyecto pide las herramientas de Visual Studio 2019, y `/p:PlatformToolset=v143` en la
orden hace que use las de 2022 sin tocarlo.

De SDL2 no se redistribuye nada en este repositorio salvo su propio punto de entrada de WinRT y dos
archivos de recursos, sin modificar y bajo su licencia zlib (ver [`../NOTICE.es.md`](../NOTICE.es.md)).

## El orden de enlazado que no es opcional

Un enlazado de WinRT necesita `vccorlib.lib` y `msvcrt.lib` **primero**, y los dos en
`IgnoreSpecificDefaultLibraries`. Si se equivoca, los errores hablan de símbolos del CRT duplicados
o ausentes, que suena a cadena de compilación corrupta. Ese orden va dentro de `sm_uwp.vcxproj`, que es
también por lo que esta receta publica un archivo de proyecto en vez de una lista de opciones que
marcar a mano.

## Cómo se verificó esto

No leyéndolo. El 2026-12-26 se siguió entero [`docs/INSTALL.es.md`](INSTALL.es.md) desde una carpeta vacía, con un
clon nuevo de `snesrev/sm` en `578f90b` y el zip de SDL2 tal como está publicado:

| Qué se comprobó | Resultado |
|---|---|
| El parche aplica a una copia limpia | Sí, con `git apply --check` primero |
| El árbol que deja la receta, contra el árbol del que salió el paquete de las consolas | Los seis archivos copiados y 3 de los 4 parcheados son idénticos; `src/main.c` cambia en lo que arregla la 1.1.0 y en la redacción de un comentario |
| Compilar, empaquetar y firmar | Sí: 29 segundos desde cero, SDL2 incluido, y el paquete sale firmado |
| El paquete que sale | Instalado en una Series S, con sus datos subidos como dice el apartado 5: llega a la introducción, a 60 FPS. Con este no se pasó de ahí; con el que se ha jugado es con el 0.1.8.1 |
| Volver de Home | En una Series X se cortó el juego durante la introducción y se volvió a abrir: volvió a la misma escena y siguió |
| Una segunda pasada de `apply_uwp.py` | Dice que todo está en su sitio y no escribe nada |
| `--revert` | Lo deshace todo y deja la copia como estaba |

## Sobre el idioma

Los comentarios que añade esta receta al código están en español. Esta documentación está en inglés y en español.
