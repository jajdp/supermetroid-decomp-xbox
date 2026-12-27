# tools/

*(Español: [README.es.md](README.es.md))*

One script, because this port is packaged by MSBuild and not by hand.

`apply_uwp.py` applies the recipe to **your** checkout: the patch over 4 source files, six files the project does
not have, and the two things you change afterwards, the package manifest and the tiles. All or nothing: a
half-applied checkout is the one state worth protecting against.

```powershell
python tools\apply_uwp.py <your checkout>          # do it
python tools\apply_uwp.py <your checkout> --check  # report, write nothing
python tools\apply_uwp.py <your checkout> --revert # undo it all
python tools\apply_uwp.py --list                   # what every piece is for
```

It is plain Python 3, standard library only, and it takes the checkout as an argument: there is no
default pointing at anyone's machine.

**What it checks before writing anything:** that the patch is a real patch (a `.patch` that went
through a shell pipeline can arrive with its newlines stripped, and then `git apply` fails in a way
that looks like *your* checkout is wrong); that the checkout is a git work tree, so the patch can
be checked rather than attempted; and whether each copied file is already there and identical.

**What it never overwrites:** `Package.appxmanifest` and the images of `uwp-assets\`. Once they are there, they are
yours. `--revert` removes them only if they are still the way it left them.
