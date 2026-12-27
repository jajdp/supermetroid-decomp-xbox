# Dependencies

*(Español: [DEPENDENCIES.es.md](DEPENDENCIES.es.md))*

## The game project

| | |
|---|---|
| Repository | [snesrev/sm](https://github.com/snesrev/sm) |
| Commit | **`578f90b`** — what the patch was generated against |
| License | MIT (`LICENSE.txt`; GitHub does not detect it because of the file name) |

## Your own ROM

| | |
|---|---|
| File | `Super Metroid (Japan, USA) (En,Ja).sfc` |
| Size | 3,145,728 bytes |
| SHA-256 | `12b77c4bc9c1832cee8881244659065ee1d84c70c3d29e6eaf92e6798cc2ca72` |

Nothing about the ROM is distributed here. The hash is a fingerprint, so you can tell whether your
dump is the one this was built and tested with.

## Build tools

| | What is needed | Why |
|---|---|---|
| Visual Studio 2022 | With the **C++ UWP workload** and the **v143** toolset, which is its own | MSBuild compiles, packages *and* signs |
| SDL2 | **2.26.3, source**, in `third_party\SDL2\` ([`INSTALL.md`](INSTALL.md) §2 downloads it) | The desktop binaries cannot run in a packaged app: no WinRT video backend, and imports that are not there |
| Python 3 | 3.8 or later | `tools/apply_uwp.py` and the project's own scripts. Standard library only: nothing to install |
| Git | Any | The patch is applied with it |
| An Xbox Series X or Series S | In **Developer Mode**, with a user signed in | Installing a package with nobody signed in looks like a broken package |

## The console

`Microsoft.VCLibs.140.00` for x64 is installed alongside the package as a dependency. MSBuild leaves it in the
`Dependencies\x64\` folder next to the `.msix`.
