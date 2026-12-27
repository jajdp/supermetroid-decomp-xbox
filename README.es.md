# Super Metroid en la Xbox — el port UWP

Cómo coger la decompilación [snesrev/sm](https://github.com/snesrev/sm) de *Super Metroid* (Super
Nintendo, 1994) y hacerla correr **en una Xbox Series X o Series S en modo desarrollador**, como un
paquete UWP que compilas y firmas tú.

*(English: [README.md](README.md))*

No es una teoría: el paquete construido con esta receta corre en una Xbox Series X desde el 2026-09-05, y en una Series S
desde diciembre de 2026. El que tienen hoy las dos es el 0.2.0.1 (4 742 796 bytes).

## En qué consola se probó

**En una Xbox Series X y en una Xbox Series S**, las dos en modo desarrollador.

- **Series X** — donde se construyó y se probó, y donde se juega desde el 2026-09-05.
- **Series S** — jugado con mando en diciembre de 2026, y **va bien**: es el mismo paquete, sin cambiar nada para esa
  consola. Los textos del juego estaban en español, que es algo que traen los datos del juego; el programa es este.

En la Series S se ha jugado el paquete de ahora, el 0.2.0.1, con su `sm.ini`: guardar, salir a Home y volver al mismo
sitio, con su sonido. En la Series X, lo que se ha jugado con mando es la versión anterior, la 0.1.8.1; la de ahora solo
se ha manejado ahí desde un ordenador, por el Device Portal. Va a 60 FPS según el contador que pinta el propio juego, y
es lo único que se ha medido.

## Qué es este repositorio

**Una receta.** Nadie había publicado una versión UWP de este juego. Lo que hace falta es un parche
sobre 4 archivos de código —actúa con `SM_UWP` definido, así que tu compilación de
escritorio sigue haciendo lo que hacía— más seis archivos que el proyecto no tiene: el punto de entrada de WinRT,
los ayudantes de UWP, los recursos de SDL2 para WinRT y el proyecto de Visual Studio que compila y
empaqueta el objetivo UWP.

`python tools/apply_uwp.py <tu copia>` lo hace todo, comprueba antes de escribir y se niega a dejar una
copia a medias.

## Qué **no** es

Aquí **no hay ROM, ni datos del juego, ni ejecutable, ni paquete `.msix`, ni arte**. Esto no puede
dar un juego jugable por sí solo, y nada de lo que te puedas descargar aquí es un juego. Necesitas
tu propio volcado legal del cartucho. Ver [`NOTICE.es.md`](NOTICE.es.md).

Los mosaicos del paquete tampoco están: los de la consola de verdad se hicieron con el arte del
propio juego, que es de Nintendo. La receta hace siete de color liso para que compile, y
[`docs/ASSETS.es.md`](docs/ASSETS.es.md) explica cómo poner los tuyos.

## Qué hace falta antes

| | |
|---|---|
| El proyecto del juego | [snesrev/sm](https://github.com/snesrev/sm) en el commit **`578f90b`**, que es contra el que se generó el parche |
| Tu propia ROM | `Super Metroid (Japan, USA) (En,Ja).sfc`, 3 145 728 bytes, SHA-256 `12b77c4bc9c1832cee8881244659065ee1d84c70c3d29e6eaf92e6798cc2ca72` |
| Visual Studio | 2022 con la **carga de trabajo de C++ para UWP**: MSBuild es quien compila, empaqueta y firma |
| SDL2 | **2.26.3, en código fuente**, dentro de la copia. Los binarios de escritorio no sirven: una app empaquetada necesita la parte de WinRT compilada dentro. Lo descarga [`docs/INSTALL.es.md`](docs/INSTALL.es.md) |
| Python 3 | Para `tools/apply_uwp.py` y para los guiones del propio proyecto. Solo biblioteca estándar |
| Una Xbox en modo desarrollador | Y un certificado para firmar, que creas tú ([`docs/INSTALL.es.md`](docs/INSTALL.es.md) apartado 3) |

## Cómo va

```powershell
# 1. parchear tu copia y poner en ella los archivos nuevos
python tools\apply_uwp.py C:\sm

# 2. SDL2 2.26.3, en código fuente, en C:\sm\third_party\SDL2
# 3. tu certificado, y tu nombre en C:\sm\Package.appxmanifest

# 4. compilar, empaquetar y firmar
msbuild src\sm_uwp.vcxproj /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v143 `
  /p:AppxBundle=Never /p:UapAppxPackageBuildMode=SideloadOnly `
  /p:AppxPackageSigningEnabled=true /p:PackageCertificateThumbprint=<la huella de tu certificado>
```

Después se instala el paquete por el Device Portal de la consola y se suben dos archivos al `LocalState` de la app:
tu ROM, con el nombre `sm.smc`, y `sm.ini`, los ajustes del proyecto. Todos los pasos, con su orden:
**[`docs/INSTALL.es.md`](docs/INSTALL.es.md)**.

**Si ya lo tienes instalado**, el [apartado 6](docs/INSTALL.es.md#6-actualizarlo-más-adelante) lo actualiza. Si vienes de la
1.1.0 o anterior, explica también cómo conservar tu partida.

## Qué hubo que resolver

| | Síntoma | Arreglo |
|---|---|---|
| 1 | En UWP el proceso no arranca por `main()` | El punto de entrada de WinRT de SDL2 (`SDL_winrt_main_NonXAML.cpp`) más el arranque que trae el parche |
| 2 | El host de escritorio escribe junto al ejecutable, y en una consola un paquete no puede contar con eso | Todo lo que escribe el juego va al `LocalState` de la app, también la partida del cartucho |
| 3 | El mezclador de volumen del sistema no compilaba | Es COM solo de escritorio. Se compila fuera bajo el define, y el port deja el volumen a la consola |
| 4 | Una app empaquetada lee los mandos de otra manera | Lo hace la parte de WinRT de SDL2, por `Windows.Gaming.Input`, y el juego sigue con las mismas llamadas a SDL |
| 5 | El SDL2 de escritorio no funciona dentro de un AppContainer | SDL2 2.26.3 se vendoriza y se compila para WinRT junto al proyecto |
| 6 | Un enlazado de UWP falla por símbolos del CRT duplicados o ausentes | `vccorlib.lib` y `msvcrt.lib` tienen que ir primero y estar en `IgnoreSpecificDefaultLibraries`; ese orden está en el `.vcxproj` |
| 7 | Salir a Home acaba con el juego: el modo desarrollador no lo suspende | Guarda su estado cada diez segundos y lo recupera al abrirlo otra vez |

El detalle está en **[`docs/HOW-IT-WORKS.es.md`](docs/HOW-IT-WORKS.es.md)**.

## Cómo se verificó

No leyéndolo. El 2026-12-26 se siguió entero [`docs/INSTALL.es.md`](docs/INSTALL.es.md) desde una carpeta vacía, con sus
propias órdenes, un clon nuevo de `snesrev/sm` en `578f90b` y el zip de SDL2 tal como está publicado. Los paquetes que
salieron se instalaron en las dos consolas y se manejaron desde un ordenador:

| Qué se comprobó | Resultado |
|---|---|
| De nada a un paquete firmado | Sí. Compilar lleva alrededor de medio minuto, SDL2 incluido |
| Instalarlo, con sus dos archivos | Hasta la introducción, a 60 FPS, en una Series X |
| Actualizarlo desde la 1.1.0 | Con la partida movida como dice el apartado 6, vuelve y sigue ahí después de actualizar otra vez, en una Series S. En una Series X, el juego la escribe en su sitio nuevo |
| Volver de Home | Cortado durante la introducción y abierto otra vez, en una Series X: vuelve a la misma escena |
| Con mando, después | El paquete que tienen esas consolas, el 0.2.0.1, en una Series S: guardar, salir a Home y volver al mismo sitio, con su sonido |
| **Sin probar** con esta versión | Un mando en una Series X |

La lista entera está en [`docs/HOW-IT-WORKS.es.md`](docs/HOW-IT-WORKS.es.md#cómo-se-verificó-esto).

## Créditos y licencia

**Casi nada de lo que hace que esto funcione es nuestro.** Este repositorio es una receta que une el trabajo de otros; sin cualquiera de estas piezas no habría port.

| Qué hace | Quién lo hizo | Licencia |
|---|---|---|
| **[sm](https://github.com/snesrev/sm)** — decompila *Super Metroid* | **snesrev** | MIT |
| **[SDL](https://github.com/libsdl-org/SDL)** — ventana, mando y audio | **Sam Lantinga** and the SDL contributors | zlib |

**La receta de empaquetado, las herramientas y esta documentación** son de **Recompilaciones**.

Port y herramientas de **Recompilaciones**, bajo la [licencia MIT](LICENSE).

De trabajo ajeno, este repositorio lleva: `uwpfunc.cpp` y `uwpfunc.h`, del **port UWP de zelda3**
(MIT), y tres archivos de SDL2 (**zlib**). Los dos están acreditados en
[`NOTICE.es.md`](NOTICE.es.md), que además mide exactamente cuánto se cita del proyecto del juego:
126 líneas de contexto en el parche, y nada más.

*Super Metroid* es © Nintendo. Este proyecto no está afiliado con ellos, ni con Microsoft, ni con los
autores de la decompilación, y no distribuye nada que les pertenezca. Los titulares de derechos
pueden escribir a **jajdpmail@gmail.com**.
