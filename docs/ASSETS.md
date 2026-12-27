# Package tiles — seven images, and they can be yours

*(Español: [ASSETS.es.md](ASSETS.es.md))*

This repository ships **no artwork**. The tiles on the consoles this was tested on were made from *Super Metroid*'s own
art, which belongs to Nintendo, so they are not here ([`../NOTICE.md`](../NOTICE.md)).

So that it builds from the first try, `apply_uwp.py` leaves seven **plain-colour** images in the `uwp-assets\`
folder of your checkout. To use your own, save them on top, with the same names and the same sizes, and build again.
The script never overwrites an image that is already there.

| File | Size | What the console does with it |
|---|---|---|
| `Square150x150Logo.png` | 150×150 | **The tile you actually see** in My games & apps |
| `SplashScreen.png` | 620×300 | **The loading screen**, the other image you really see |
| `Square44x44Logo.png` | 44×44 | Small icon, in lists |
| `StoreLogo.png` | 50×50 | The package's logo |
| `Wide310x150Logo.png` | 310×150 | The wide tile: the manifest asks for it, the console does not draw it |
| `SmallTile.png` | 71×71 | The same |
| `LargeTile.png` | 310×310 | The same |

Three things that are easy to get wrong:

- **Exact sizes.** The console does not rescale them: an odd size shows up cropped or padded.
- **PNG, with real transparency where you want it.** The manifest's background is transparent, so the dashboard
  shows through wherever your image is transparent.
- **Nothing extra inside.** A PNG saved by a screenshot tool can carry a path or a machine name, which is a strange
  thing to share along with an image.
