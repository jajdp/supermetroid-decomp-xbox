# How it works

*(Español: [HOW-IT-WORKS.es.md](HOW-IT-WORKS.es.md))*

## What a UWP build changes, and what it does not

The game itself is untouched: the decompilation keeps doing what it does, and every line this
recipe adds sits behind `#ifdef SM_UWP`. What changes is everything around it, because a packaged
app on a console lives under rules a desktop build never meets:

- **It does not start at `main()`.** The process begins at `CoreApplication`. SDL2 ships the shell
  for that (`SDL_winrt_main_NonXAML.cpp`), and the patch wires the game's startup into it.
- **It cannot write next to its executable.** An installed package is read-only, so the data folder
  moves to the app's `LocalState`. That is also why the game data has to be uploaded there by hand
  once (`docs/INSTALL.md` section 5).
- **Parts of the desktop host simply do not exist.** The system volume mixer is desktop-only COM:
  it is compiled out, and the console's own volume takes over.
- **The gamepad comes from somewhere else.** `uwpfunc.cpp` reads it through
  `Windows.Gaming.Input`.

## Coming back from Home

A console in Developer Mode does not suspend a game when you press the Xbox button: it **ends** it, and the warning it
gives leaves no time to save. The project can already save its whole state and load it at start-up, so what the patch
adds is saving it every ten seconds, once a frame is complete: often enough to lose little, seldom enough not to
hammer the disk.

A state is only good for the build that wrote it. Next to it goes a mark with the path of the executable, which on a
console carries the version of the package, and a state with another mark is discarded: after an update the game starts
from the beginning, with the cartridge's own save intact.

## SDL2 has to be built, not downloaded

This is the step that catches people. SDL2's desktop binaries are not usable inside an
AppContainer: they import libraries that are not there and they lack the WinRT video backend. So
2.26.3 goes **as source** into the checkout and is compiled with the project. Its own project file asks
for the tools of Visual Studio 2019, and `/p:PlatformToolset=v143` on the command line makes it use
those of 2022 without touching it.

Nothing of SDL2 is redistributed in this repository except its own WinRT entry point and two
resource files, unmodified and under its zlib license (see [`../NOTICE.md`](../NOTICE.md)).

## The link order that is not optional

A WinRT link needs `vccorlib.lib` and `msvcrt.lib` **first**, and both listed in
`IgnoreSpecificDefaultLibraries`. Get it wrong and the errors are about duplicate or missing CRT
symbols, which read like a corrupted toolchain. That ordering is baked into `sm_uwp.vcxproj`, which is
also why this recipe ships a project file rather than a list of settings to click through.

## How this was verified

Not by reading it. On 2026-12-26 the whole of [`docs/INSTALL.md`](INSTALL.md) was followed from an empty folder,
with a fresh clone of `snesrev/sm` at `578f90b` and the SDL2 zip as published:

| What was checked | Result |
|---|---|
| The patch applies to a clean checkout | Yes, with `git apply --check` first |
| The tree the recipe leaves, against the one the package on the consoles was built from | The six copied files and 3 of the 4 patched ones are identical; `src/main.c` differs in what 1.1.0 fixes, and in the wording of one comment |
| Build, package and sign | Yes: 29 seconds from nothing, SDL2 included, and the package comes out signed |
| The package that comes out | Installed on a Series S, with its data uploaded as in section 5: it gets to the introduction, at 60 FPS. That is as far as this one was taken; the one that has been played is the 0.1.8.1 |
| Coming back from Home | On a Series X, the game was cut off during the introduction and opened again: it came back to the same scene and went on |
| A second run of `apply_uwp.py` | Reports everything in place and writes nothing |
| `--revert` | Undoes it all and leaves the checkout as it was |

## A note on language

The comments this recipe adds to the code are in Spanish. This documentation is in English and Spanish.
