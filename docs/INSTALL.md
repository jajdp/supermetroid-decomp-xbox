# Install — from a clean checkout to the game running on the console

*(Español: [INSTALL.es.md](INSTALL.es.md))*

## 0. Where to type this, and what has to be there

**Everything goes in one window: "Developer PowerShell for VS 2022".** Press **Windows**, type `developer
powershell`, press **Enter**, and leave it open until the end. It is a normal PowerShell that already knows
where `msbuild` is. **Do not run it as administrator**: the certificate of section 3 is created in the store of
whoever runs the command.

| | How to know it is there |
|---|---|
| **Visual Studio 2022** (Community is enough) with the **C++ UWP workload**: in the Visual Studio Installer, "Windows application development", with the C++ tools for UWP ticked | `msbuild -version` answers with a number |
| **Git** | `git --version` answers |
| **Python 3** | `python --version` answers with 3.8 or later |
| **Your own ROM**: `Super Metroid (Japan, USA) (En,Ja).sfc` | [`DEPENDENCIES.md`](DEPENDENCIES.md) has its size and its hash |
| **An Xbox Series X or Series S in Developer Mode**, with the Device Portal turned on in Dev Home | `https://<console ip>:11443` opens in a browser |

The commands below use two folders. Change them if yours are others: `C:\sm` for the game project and
`C:\supermetroid-decomp-xbox` for this repository.

## 1. The two checkouts and the game data

```powershell
git clone https://github.com/jajdp/supermetroid-decomp-xbox.git C:\supermetroid-decomp-xbox
git clone https://github.com/snesrev/sm.git C:\sm
cd C:\sm
git checkout 578f90b
```

That commit is what the patch was generated against. A later one may still work: the script of the next section
checks it and tells you before writing anything.

Then the game data, which here is the ROM itself: this project reads it while it runs, so there is nothing to
extract. Leave a copy with the name the game looks for:

```powershell
copy "<your ROM>.sfc" C:\sm\sm.smc
```

## 2. Apply the recipe

```powershell
python C:\supermetroid-decomp-xbox\tools\apply_uwp.py C:\sm
```

It patches four files, copies in the six the project does not have, and leaves two things that are **yours to
change**: `Package.appxmanifest`, the package's identity, and `uwp-assets\`, seven plain-colour tiles so that it
builds from the first try ([`ASSETS.md`](ASSETS.md) explains how to put your own). It never overwrites those two.

`--check` only reports, `--revert` undoes everything and `--list` explains each piece.

Then **SDL2 2.26.3, as source**. The desktop SDL2 does not work inside a packaged app, so the build compiles its
own. These lines download it and leave it where the project looks for it:

```powershell
curl.exe -L -o "$env:TEMP\SDL2-2.26.3.zip" https://github.com/libsdl-org/SDL/releases/download/release-2.26.3/SDL2-2.26.3.zip
Expand-Archive "$env:TEMP\SDL2-2.26.3.zip" "$env:TEMP\SDL2-2.26.3"
Move-Item "$env:TEMP\SDL2-2.26.3\SDL2-2.26.3" C:\sm\third_party\SDL2
Test-Path C:\sm\third_party\SDL2\VisualC-WinRT\SDL-UWP.vcxproj
```

The last line has to answer `True`. The zip is 9,437,272 bytes, SHA-256
`3e46df1eb1be30448cf7c7f3fc0991980f0ef867c2412ab7bc925b631e5dc09c`.

## 3. Your certificate, and your name in the package

The console only installs signed packages, and it accepts one you sign yourself. Create the certificate **once**;
change `Your Name` in the first line to what you like:

```powershell
$subject = "CN=Your Name"
$cert = New-SelfSignedCertificate -Type Custom -Subject $subject -KeyUsage DigitalSignature `
  -FriendlyName "UWP dev" -CertStoreLocation "Cert:\CurrentUser\My" `
  -TextExtension @("2.5.29.37={text}1.3.6.1.5.5.7.3.3", "2.5.29.19={text}")
$cert.Thumbprint
```

It prints the thumbprint, 40 characters. If you already have a certificate of your own, use it instead:
`$cert = Get-ChildItem Cert:\CurrentUser\My | Where-Object Subject -eq "CN=Your Name"`.

Now open `C:\sm\Package.appxmanifest` in a text editor and change the three `CHANGE-ME`:

| Where | What to put |
|---|---|
| `Name="CHANGE-ME-…"` | The internal name of the package: letters, digits and dashes, no spaces |
| `Publisher="CN=CHANGE-ME"` | **Exactly** the `$subject` of the certificate, `CN=` included |
| `<PublisherDisplayName>` | The name people see |

⚠ `Name` and `Publisher` together are how the console recognises the game, and its data folder — where the game
data and your saves live — hangs off them. Choose them once and leave them alone.

## 4. Build, package and sign

```powershell
cd C:\sm
msbuild src\sm_uwp.vcxproj /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v143 `
  /p:AppxBundle=Never /p:UapAppxPackageBuildMode=SideloadOnly `
  /p:AppxPackageSigningEnabled=true /p:PackageCertificateThumbprint=$($cert.Thumbprint)
```

MSBuild does the three things in one go, SDL2 included, in about half a minute. Two of those options are the ones
people miss:

- **`PlatformToolset=v143`**: SDL2's project asks for the tools of Visual Studio 2019 (`v142`), and without this it
  stops with `error MSB8020`.
- **`AppxPackageSigningEnabled` and the thumbprint**: without them MSBuild finishes well, but the package comes out
  **unsigned** and the console rejects it.

The package is `C:\sm\src\AppPackages\sm_uwp\sm_uwp_0.1.8.0_x64_Test\sm_uwp_0.1.8.0_x64.msix`. Next to it,
in `Dependencies\x64\`, is `Microsoft.VCLibs.x64.14.00.appx`, which the console needs too.

If you closed the window since section 3, `$cert` is empty: run the `Get-ChildItem` line of that section first.

## 5. Install it, and put the game data in place

1. On the console, sign in with a user. With nobody signed in, the package installs and then nothing opens.
2. In a browser, open the **Device Portal**: `https://<console ip>:11443`, with the user and the password of Dev Home.
3. **Add** → choose the `.msix` → **Next** → choose `Microsoft.VCLibs.x64.14.00.appx` → **Start**.
4. **Open the game once and close it.** It has no data yet, so all it shows is a message: `unable to load rom`. That first time
   is what creates its data folder.
5. In the portal, **File explorer** → `LocalAppData` → the package → `LocalState`, and upload `C:\sm\sm.smc`.
6. Open the game again.

⚠ **Upload the file as it is, never inside a `.zip`.** What the portal unpacks gets permissions a packaged app
cannot open, and the game behaves as if the file were not there.

## 6. When something goes wrong

| What you see | What it is |
|---|---|
| `msbuild` is not recognised | It is not the window of section 0 |
| `error MSB8020` … `v142` | `/p:PlatformToolset=v143` is missing (section 4) |
| The UWP targets cannot be found | The C++ UWP workload is not installed (section 0) |
| `Could not find file '…\Package.appxmanifest'` | `apply_uwp.py` has not been run on that checkout (section 2) |
| Link errors about SDL symbols | `third_party\SDL2` is not there or has a folder too many (section 2) |
| The console rejects the package | It is unsigned (section 4), or `Publisher` is not the certificate's subject, letter by letter (section 3) |
| It installs and nothing opens | Nobody is signed in on the console |
| `unable to load rom` | `sm.smc` is not in `LocalState`, or it was uploaded inside a zip (section 5) |
