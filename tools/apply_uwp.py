#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply this repository's UWP recipe to your own checkout of snesrev/sm.

Three things happen here, and the last two are what make this port different from a plain patch:

  1. one patch over four source files, which only takes effect with `SM_UWP` defined, so your
     desktop build keeps working as it did;
  2. six files that did not exist in the project are copied in — the WinRT entry point,
     the UWP helpers, the SDL2 WinRT resources and the Visual Studio project that builds the
     package;
  3. the two things that are yours to change are left where the project looks for them: the package
     manifest, at the root of the checkout, and seven plain-colour tiles in uwp-assets/.

    python tools/apply_uwp.py <path-to-game-checkout>
    python tools/apply_uwp.py <path-to-game-checkout> --check     # dry run, writes nothing
    python tools/apply_uwp.py <path-to-game-checkout> --revert    # undo it all
    python tools/apply_uwp.py --list                              # what each piece is

Idempotent: a second run reports what is already in place and writes nothing. The patch is checked by
asking git itself (`git apply --reverse --check`); the copied files, by comparing bytes. Nothing is
written if it cannot all be done, because a half-applied recipe is the one state worth protecting
against. The manifest and the tiles are never overwritten: once they are there, they are yours.
"""
import argparse
import filecmp
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, 'reconfigure'):
        stream.reconfigure(encoding='utf-8', errors='replace')

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
PATCHES = REPO / 'patches'
SRC = REPO / 'src'
MANIFEST = REPO / 'package' / 'Package.appxmanifest'

PATCH = '01-game-src.patch'

# (file in src/ of this repo, where it goes in the checkout, what it is)
COPIES = (
    ('uwpfunc.cpp', 'src',
     'The UWP helpers: where the data folder of the app is, creating saves\\ in it, and\n'
     '      swapping one file for another in a single step. The first two are taken from the\n'
     '      zelda3 UWP port (MIT), same engine family, and credited in NOTICE.md.'),
    ('uwpfunc.h', 'src', 'Its header.'),
    ('sm_uwp.vcxproj', 'src',
     'The Visual Studio project that builds and packages the UWP target: x64 only,\n'
     '      ApplicationType = Windows Store, paths anchored to $(ProjectDir)..\\ so it works\n'
     '      from any folder, and vccorlib.lib/msvcrt.lib ordered the way a WinRT link needs.'),
    ('SDL_winrt_main_NonXAML.cpp', '.',
     'SDL2\'s own WinRT entry point (zlib). In UWP the process starts at\n'
     '      CoreApplication, not at main(), and this is the shell SDL ships for that.'),
    ('SDL2-WinRTResources.rc', '.', 'SDL2\'s WinRT resource script (zlib).'),
    ('SDL2-WinRTResource_BlankCursor.cur', '.', 'The blank cursor it references (zlib).'),
)

# The seven images the manifest and the Visual Studio project name, with the size of each one.
TILES = (
    ('Square150x150Logo.png', 150, 150),
    ('Square44x44Logo.png', 44, 44),
    ('StoreLogo.png', 50, 50),
    ('SplashScreen.png', 620, 300),
    ('Wide310x150Logo.png', 310, 150),
    ('SmallTile.png', 71, 71),
    ('LargeTile.png', 310, 310),
)
TILE_COLOUR = (38, 70, 83)

PATCH_WHAT = """Four source files: src/main.c, src/config.c, src/sm_rtl.c and\n      src/platform/win32/volume_control.h.\n      It takes effect with SM_UWP defined: the WinRT startup path, the app's\n      data folder for everything the game writes, coming back from Home,\n      the frame rate counter, and the system volume mixer compiled out\n      (it is desktop-only COM)."""


def plain_png(width, height):
    """A PNG of one flat colour, written by hand so that nothing has to be installed."""
    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data
                + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff))
    row = b'\0' + bytes(TILE_COLOUR) * width
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(row * height, 9)) + chunk(b'IEND', b''))


def yours(root):
    """The manifest and the tiles: (path in the checkout, the bytes this script would write)."""
    out = [(root / 'Package.appxmanifest', MANIFEST.read_bytes())]
    out += [(root / 'uwp-assets' / name, plain_png(w, h)) for name, w, h in TILES]
    return out


def run(cmd, cwd):
    return subprocess.run([str(c) for c in cmd], cwd=str(cwd), capture_output=True,
                          text=True, errors='replace')


def sane(patch):
    raw = patch.read_bytes()
    if not raw:
        return 'it is empty'
    if b'@@ -' not in raw:
        return 'it has no hunk header (@@), so it is not a unified diff'
    if b'\n' not in raw:
        return ('it has no line breaks at all -- %d bytes on a single line. Something rewrote it '
                'after git produced it' % len(raw))
    if not raw.endswith(b'\n'):
        return 'it does not end in a newline, and git apply needs that'
    return None


def patch_state(root, patch):
    forward = run(['git', 'apply', '--check', str(patch)], root)
    if forward.returncode == 0:
        return 'pending'
    reverse = run(['git', 'apply', '--reverse', '--check', str(patch)], root)
    if reverse.returncode == 0:
        return 'applied'
    return 'stuck: ' + (forward.stderr.strip().splitlines() or ['git apply refused it'])[-1]


def copy_state(root):
    falta, distinto, igual = [], [], []
    for nombre, destino_rel, _que in COPIES:
        origen = SRC / nombre
        destino = root / destino_rel.replace('/', '\\') / nombre
        if not destino.is_file():
            falta.append(nombre)
        elif filecmp.cmp(str(origen), str(destino), shallow=False):
            igual.append(nombre)
        else:
            distinto.append(nombre)
    return falta, distinto, igual


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('checkout', nargs='?', type=Path, help='root of your snesrev/sm checkout')
    ap.add_argument('--check', action='store_true', help='report only, write nothing')
    ap.add_argument('--revert', action='store_true', help='undo it all')
    ap.add_argument('--list', action='store_true', help='print what each piece does')
    a = ap.parse_args()

    if a.list:
        print('%s  ->  <checkout>' % PATCH)
        print('      ' + PATCH_WHAT + '\n')
        for nombre, destino, que in COPIES:
            print('%s  ->  <checkout>/%s' % (nombre, destino if destino != '.' else ''))
            print('      ' + que + '\n')
        print('Package.appxmanifest  ->  <checkout>/   (only if it is not there)')
        print('      The identity of the package. Change the three CHANGE-ME in it before building.\n')
        print('%d plain-colour tiles  ->  <checkout>/uwp-assets/   (only the ones missing)' % len(TILES))
        print('      So that it builds from the first try. docs/ASSETS.md says how to put your own.\n')
        return 0

    if a.checkout is None:
        ap.error('pass the path to your checkout (there is no default: this script never guesses '
                 'a path)')
    root = a.checkout.expanduser().resolve()
    if not root.is_dir() or not (root / 'src').is_dir():
        sys.exit('that does not look like a snesrev/sm checkout: expected a src/ folder inside '
                 '%s' % root)
    p = run(['git', 'rev-parse', '--is-inside-work-tree'], root)
    if p.returncode or p.stdout.strip() != 'true':
        sys.exit('%s is not a git work tree, so the patch cannot be checked before it is written.'
                 % root)

    patch = PATCHES / PATCH
    if not patch.is_file():
        sys.exit('missing patch: %s' % patch)
    if not MANIFEST.is_file():
        sys.exit('missing manifest: %s' % MANIFEST)
    mal = sane(patch)
    if mal:
        sys.exit('%s is damaged: %s.\nRe-download the repository; this is not a problem with your '
                 'checkout.' % (patch.name, mal))

    estado = patch_state(root, patch)
    falta, distinto, igual = copy_state(root)
    mine = yours(root)
    lacking = [(p, data) for p, data in mine if not p.is_file()]
    print('patch                     %s' % estado.split(':')[0])
    print('copied files              %d in place, %d missing, %d different'
          % (len(igual), len(falta), len(distinto)))
    print('manifest and tiles        %d in place, %d missing' % (len(mine) - len(lacking), len(lacking)))
    if estado.startswith('stuck'):
        print('\n%s: %s' % (PATCH, estado), file=sys.stderr)
        sys.exit('\nNothing was written. It is one of these three:\n'
                 '  - the checkout carries the patch of an earlier version of this recipe:\n'
                 '    docs/INSTALL.md, section 6, says how to update it;\n'
                 '  - it is not the commit this recipe was written against (docs/DEPENDENCIES.md);\n'
                 '  - it has changes of your own in the files the patch touches.')

    if a.revert:
        untouched = [p for p, data in mine if p.is_file() and p.read_bytes() == data]
        if estado == 'pending' and not igual and not distinto and not untouched:
            print('\nNothing to do: nothing of this recipe is in that checkout.')
            return 0
        if a.check:
            print('\n--check: would revert the patch and remove %d file(s).'
                  % (len(igual) + len(distinto) + len(untouched)))
            return 0
        if estado == 'applied':
            r = run(['git', 'apply', '--reverse', str(patch)], root)
            if r.returncode:
                print(r.stdout, r.stderr, file=sys.stderr)
                sys.exit('could not revert the patch')
            print('reverted  %s' % PATCH)
        for nombre, destino_rel, _que in COPIES:
            destino = root / destino_rel.replace('/', '\\') / nombre
            if destino.is_file():
                destino.unlink()
                print('removed   %s' % nombre)
        for p in untouched:
            p.unlink()
            print('removed   %s' % p.relative_to(root))
        folder = root / 'uwp-assets'
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
        for p, _data in mine:
            if p.is_file():
                print('kept      %s (you changed it)' % p.relative_to(root))
        return 0

    if estado == 'applied' and not falta and not distinto and not lacking:
        print('\nNothing to do: everything is already applied.')
        return 0
    if a.check:
        print('\n--check: would %sapply the patch and write %d file(s). Nothing was written.'
              % ('' if estado == 'pending' else 'not ', len(falta) + len(distinto) + len(lacking)))
        return 0

    if estado == 'pending':
        r = run(['git', 'apply', str(patch)], root)
        if r.returncode:
            print(r.stdout, r.stderr, file=sys.stderr)
            sys.exit('the patch failed; nothing else was written')
        print('applied   %s' % PATCH)
    for nombre, destino_rel, _que in COPIES:
        origen = SRC / nombre
        carpeta = root / destino_rel.replace('/', '\\')
        carpeta.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen, carpeta / nombre)
        print('copied    %s -> %s' % (nombre, destino_rel))

    for p, data in lacking:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        print('written   %s' % p.relative_to(root))

    print('\nDone. Next: SDL2, your certificate and your name in Package.appxmanifest '
          '(docs/INSTALL.md,\nsections 2 and 3).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
