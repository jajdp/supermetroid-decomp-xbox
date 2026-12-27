# Changelog

All notable changes to this recipe. Dates are `YYYY-MM-DD`.

## 1.1.2 — 2026-12-27

Nothing changes in the recipe: only the documentation does. Coming from 1.1.1, there is nothing to do.

### Changed

- **The package on the consoles, 0.2.0.1, has been played with a controller on a Series S**: saving, going out to Home and
  coming back to the same place, with its sound. The README used to say that it had only been driven from a computer.
- What is still to be tried: a controller on a Series X.

## 1.1.1 — 2026-12-26

**If you have it installed from 1.1.0 or earlier, move your save once, after updating.** It is in the folder of the old
version, and [`docs/INSTALL.md`](docs/INSTALL.md), section 6, says how.

### Fixed

- **Updating no longer costs you the cartridge's save.** The game kept it in the folder of the package, and every version
  has a folder of its own. After an update the game did not find the save, and could not write a new one either, because
  the console only lets it write there the first time a package is installed. It is in `LocalState` now, with everything
  else the game writes.
- **The guide uploads `sm.ini` too**, the project's settings. The game runs without it, but it is with that file that this
  port has been played, and the guide did not mention it.
- **A state cut short no longer keeps the game from opening.** With a power cut while it was being written, the game stopped
  at `fread failed` from then on. It is written apart now, and swapped in one step; and one that is not whole is
  discarded.
- `apply_uwp.py` says what to do when the checkout carries the patch of an earlier version.
- The documentation said that the whole patch is behind `#ifdef SM_UWP`, and that `uwpfunc.cpp` reads the controller. The
  first was not true of every line, and the controller is SDL2's doing. `docs/HOW-IT-WORKS.md` tells both as they are.

### Added

- `docs/INSTALL.md`, section 6: how to update it.
- What R3 does: it hides the frame rate.

The package on the consoles is now 0.2.0.1.

## 1.1.0 — 2026-12-26

### Added

- **It has now been played on an Xbox Series S, and it runs well.** The README used to say that console had never
  been tried, because it had not. It is the same package as on the Series X, with nothing changed for it, and nothing
  was measured on it.
- `apply_uwp.py` also leaves the two things the build could not do without and nobody was told about: the package
  manifest at the root of the checkout, and seven plain-colour tiles in `uwp-assets\`. It never overwrites them, so
  they are yours to change.

### Fixed

- **Coming back from Home puts you where you were.** The patch saved the state every ten seconds, but it was thrown away
  at every start: the mark that says which build wrote it was read into 64 bytes, and the path it holds is longer, so it
  never matched. The package on the consoles does not carry this yet.
- **The recipe could not be followed as it was written.** It has been followed again from an empty folder, step by
  step, and this is what was wrong:
  - The build stopped with `error MSB8020`: SDL2's project asks for the tools of Visual Studio 2019. The command says
    `/p:PlatformToolset=v143` now, and there is no need to open Visual Studio to convert it.
  - Then it stopped for want of `Package.appxmanifest`: nothing said that it had to be copied, nor where.
  - And when it finished, **the package was not signed**, although the guide said it would be. The command passes the
    certificate now, so the certificate comes before the build.
  - The command was split with `^` inside a PowerShell block, which PowerShell does not understand.
  - `docs/ASSETS.md` described thirteen tiles for a `package_uwp.py` that this repository does not have. There are
    seven, in a folder of the checkout. `package/Assets/`, which said the same as that page, is gone.
- `docs/INSTALL.md` is rewritten so that everything is typed in one window, with the command that downloads SDL2, how
  to know each requirement is there, and what each error means.
- The package on the consoles is 0.1.8.1, and the README still named an older one.
- The documentation said the comments of the patch are in English. They are in Spanish.

The six copied files are the same as in 1.0.4.

## 1.0.4 — 2026-11-03

### Changed

- **Passages that introduced a fact as "the same as in the other port" now state the fact.** They
  named no repository, so there was nothing for the reader to go and look up, and the fact itself
  went unsaid. The autosave comment justified its ten seconds by what other ports use. It now gives
  the reason: it balances losing little against hammering the disk.

  Still said, because the reader can act on it: everything that is **not** ours — the upstream
  project, the third-party forks, the files taken under their own license — and the sentences that
  place this port among others without naming any, which stand on their own.

## 1.0.3 — 2026-11-03

### Changed

- **This repository no longer explains itself by pointing at other repositories of this
  catalogue.** Comments and documentation introduced a decision, a trap or a default as "the same
  as in such-and-such other port of ours" — which asked anyone who came here for this game to go
  and read about a different one first. Each of those comparisons carried a fact that reads better
  stated outright, so that is what is written now.

  What is still cited is everything that is **not** ours: the upstream project, the third-party
  forks the recipe is built on, and the files taken from them under their own license.

## 1.0.2 — 2026-10-20

### Changed

- **The README now says which console this was tested on, and which one it was not.** Everything here
  was built and measured on an **Xbox Series X** in Developer Mode; a **Series S has never been tried**,
  so nothing here says anything about one. The wording used to say "Xbox Series", which reads as if it
  covered both, and it does not.

## 1.0.1 — 2026-10-16

### Fixed

- **`LICENSE`: the explanatory block named the wrong project.** Everything after the MIT text had
  been copied from another repository in this catalogue and never adapted: it said this was a
  derivative of a different project altogether, denied granting rights in a game that is not this
  one, quoted "the 57 lines of the upstream project", and listed folders this repository does not
  have. The MIT grant itself was correct all along, and `NOTICE.md` always had the right figures.
  The block now names snesrev/sm (MIT, in `LICENSE.txt`), the zelda3 UWP port (MIT) and SDL2 (zlib)
  and Super Metroid, and points at `NOTICE.md` for the measurements instead of repeating a number.

## 1.0.0 — 2026-10-14

First release. The port has been running on two Xbox Series X consoles since 2026-09-05 (package
0.1.0.1); this is the recipe for it, extracted, cleaned of anything local, and verified against a
fresh clone.

### Included

- `patches/01-game-src.patch`: 165 added lines over 4 files, all behind
  `#ifdef SM_UWP`.
- `src/`: the UWP helpers, SDL2's WinRT entry point and resources, and the Visual Studio project
  that builds the package.
- `tools/apply_uwp.py`: applies the patch **and** installs the new files, checks before writing,
  idempotent, with `--revert` and `--list`.
- `package/Package.appxmanifest` with `CHANGE-ME` identity, and documentation in English and
  Spanish.

### Verified before release

On a fresh clone of `snesrev/sm` at `578f90b`: the patch applies clean; the recipe reproduces the
tree the shipped package was built from — **4 of 4 patched files and 5 of 5
copied files identical byte for byte**; and it is idempotent, with `--revert` leaving the checkout
as it was. Detail in [`docs/HOW-IT-WORKS.md`](docs/HOW-IT-WORKS.md).
