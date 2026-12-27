# Los mosaicos del paquete — siete imágenes, y pueden ser tuyas

*(English: [ASSETS.md](ASSETS.md))*

Este repositorio **no lleva arte**. Los mosaicos de las consolas donde se probó se hicieron con el arte de
*Super Metroid*, que es de Nintendo, así que no están aquí ([`../NOTICE.es.md`](../NOTICE.es.md)).

Para que compile a la primera, `apply_uwp.py` deja siete imágenes de **color liso** en la carpeta `uwp-assets\` de
tu copia. Para usar las tuyas, guárdalas encima, con los mismos nombres y las mismas medidas, y vuelve a compilar.
El guion no sobrescribe nunca una imagen que ya esté.

| Archivo | Medida | Qué hace la consola con él |
|---|---|---|
| `Square150x150Logo.png` | 150×150 | **El mosaico que se ve de verdad** en Mis juegos y aplicaciones |
| `SplashScreen.png` | 620×300 | **La pantalla de carga**, la otra imagen que se ve de verdad |
| `Square44x44Logo.png` | 44×44 | Icono pequeño, en listas |
| `StoreLogo.png` | 50×50 | El logo del paquete |
| `Wide310x150Logo.png` | 310×150 | El mosaico ancho: lo pide el manifiesto y la consola no lo dibuja |
| `SmallTile.png` | 71×71 | Lo mismo |
| `LargeTile.png` | 310×310 | Lo mismo |

Tres cosas que es fácil equivocar:

- **Las medidas exactas.** La consola no las reescala: una medida rara sale recortada o con márgenes.
- **PNG, con transparencia de verdad donde la quieras.** El fondo del manifiesto es transparente, así que por donde
  tu imagen lo sea se ve el panel de la consola.
- **Nada de más dentro.** Un PNG guardado por una herramienta de capturas puede llevar una ruta o el nombre de un
  equipo, que es una cosa rara que compartir junto a una imagen.
