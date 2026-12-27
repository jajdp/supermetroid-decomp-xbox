# Super Metroid on Xbox — the UWP port

How to take the [snesrev/sm](https://github.com/snesrev/sm) decompilation of *Super Metroid* (Super
Nintendo, 1994) and run it **on an Xbox Series X or Series S in Developer Mode**, as a UWP package
you build and sign yourself.

*(Español: [README.es.md](README.es.md))*

It is not a theory: the package built with this recipe has been running on an Xbox Series X since 2026-09-05, and on a
Series S since December 2026. The one on both today is 0.1.8.1 (4,741,947 bytes).

## Which console this was tested on

**An Xbox Series X and an Xbox Series S**, both in Developer Mode.

- **Series X** — where it was built and tested, and where it has been played since 2026-09-05.
- **Series S** — played with a controller in December 2026, and **it runs well**: the same package, with nothing
  changed for that console. Nothing was measured on it. The game's text was in Spanish there, which is something the
  game data brings; the program is this one.

## What this repository is

**A recipe.** Nobody had published a UWP build of this game. What it takes is a patch over
4 source files — all of it behind `#ifdef SM_UWP`, so your desktop build is
untouched — plus six files the project does not have: the WinRT entry point, the UWP helpers, the
SDL2 WinRT resources, and the Visual Studio project that builds and packages the UWP target.

`python tools/apply_uwp.py <your checkout>` does it all, checks before it writes, and refuses to leave
a checkout half-applied.

## What this repository is **not**

It contains **no ROM, no game assets, no built executable, no `.msix` package and no artwork**. It
cannot produce a playable game on its own, and nothing you can download here is a game. You need
your own legally dumped copy of the cartridge. See [`NOTICE.md`](NOTICE.md).

The package tiles are not here either: the ones on the real console were made from the game's own
art, which is Nintendo's. The recipe makes seven plain-colour ones so that it builds, and
[`docs/ASSETS.md`](docs/ASSETS.md) says how to put your own.

## What you need first

| | |
|---|---|
| The game project | [snesrev/sm](https://github.com/snesrev/sm) at commit **`578f90b`**, which is what the patch is generated against |
| Your own ROM | `Super Metroid (Japan, USA) (En,Ja).sfc`, 3,145,728 bytes, SHA-256 `12b77c4bc9c1832cee8881244659065ee1d84c70c3d29e6eaf92e6798cc2ca72` |
| Visual Studio | 2022 with the **C++ UWP workload**: MSBuild is what builds, packages and signs |
| SDL2 | **2.26.3, as source**, inside the checkout. The desktop binaries will not do: a packaged app needs the WinRT part compiled in. [`docs/INSTALL.md`](docs/INSTALL.md) downloads it |
| Python 3 | For `tools/apply_uwp.py` and for the project's own scripts. Standard library only |
| An Xbox in Developer Mode | And a certificate to sign with, which you create yourself ([`docs/INSTALL.md`](docs/INSTALL.md) section 3) |

## How it goes

```powershell
# 1. patch your checkout, and put the new files in it
python tools\apply_uwp.py C:\sm

# 2. SDL2 2.26.3, as source, in C:\sm\third_party\SDL2
# 3. your certificate, and your name in C:\sm\Package.appxmanifest

# 4. build, package and sign
msbuild src\sm_uwp.vcxproj /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v143 `
  /p:AppxBundle=Never /p:UapAppxPackageBuildMode=SideloadOnly `
  /p:AppxPackageSigningEnabled=true /p:PackageCertificateThumbprint=<your certificate's thumbprint>
```

Then the package is installed through the console's Device Portal, and one file goes to the app's `LocalState`:
your ROM, renamed to `sm.smc`. Every step, with its command: **[`docs/INSTALL.md`](docs/INSTALL.md)** ([en español](docs/INSTALL.es.md)).

## What it had to solve

| | Symptom | Fix |
|---|---|---|
| 1 | In UWP the process does not start at `main()` | SDL2's own WinRT entry point (`SDL_winrt_main_NonXAML.cpp`) plus the startup path in the patch |
| 2 | The desktop host writes next to the executable, which is read-only once installed | The data folder moves to the app's `LocalState`, which is the only place a packaged app may write |
| 3 | The system volume mixer would not compile | It is desktop-only COM. Compiled out behind the define, and the port leaves volume to the console |
| 4 | No gamepad | Read through `Windows.Gaming.Input` in `uwpfunc.cpp` |
| 5 | The desktop SDL2 does not work in an AppContainer | SDL2 2.26.3 is vendored and compiled for WinRT with the project |
| 6 | A UWP link fails with duplicate or missing CRT symbols | `vccorlib.lib` and `msvcrt.lib` have to come first and be listed in `IgnoreSpecificDefaultLibraries`; that ordering is in the `.vcxproj` |
| 7 | Going Home ends the game: Developer Mode does not suspend it | It saves its state every ten seconds and picks it up when you open it again |

The detail is in **[`docs/HOW-IT-WORKS.md`](docs/HOW-IT-WORKS.md)**.

## How it was verified

Not by reading it. On 2026-12-26 the whole of [`docs/INSTALL.md`](docs/INSTALL.md) was followed from an empty folder,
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

## Credits and license

**Almost none of what makes this work is ours.** This repository is a recipe that glues together other people's work; without any one of these pieces there would be no port at all.

| What it does | Who made it | License |
|---|---|---|
| **[sm](https://github.com/snesrev/sm)** — decompiles *Super Metroid* | **snesrev** | MIT |
| **[SDL](https://github.com/libsdl-org/SDL)** — window, input and audio | **Sam Lantinga** and the SDL contributors | zlib |

**The packaging recipe, the tooling and this documentation** are by **Recompilaciones**.

Port and tooling by **Recompilaciones**, under the [MIT License](LICENSE).

Of other people's work this repository carries: `uwpfunc.cpp` and `uwpfunc.h`, from the **zelda3
UWP port** (MIT), and three SDL2 files (**zlib**). Both are credited in
[`NOTICE.md`](NOTICE.md), which also measures exactly how much is quoted from the game project
itself: 102 context lines in the patch, and nothing else.

*Super Metroid* is © Nintendo. This project is not affiliated with them, with Microsoft, or with the
authors of the decompilation, and it distributes nothing that belongs to them. Rights holders can
write to **jajdpmail@gmail.com**.
