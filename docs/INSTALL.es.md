# Instalación — de una copia limpia al juego corriendo en la consola

*(English: [INSTALL.md](INSTALL.md))*

## 0. Dónde se escribe esto, y qué tiene que haber

**Todo va en una sola ventana: «Developer PowerShell for VS 2022».** Pulsa **Windows**, escribe `developer
powershell`, pulsa **Entrar** y déjala abierta hasta el final. Es una PowerShell normal que ya sabe dónde está
`msbuild`. **No la abras como administrador**: el certificado del apartado 3 se crea en el almacén de quien
ejecuta la orden.

| | Cómo saber que está |
|---|---|
| **Visual Studio 2022** (basta la edición Community) con la **carga de trabajo de C++ para UWP**: en el Visual Studio Installer, «Desarrollo de aplicaciones de Windows», con las herramientas de C++ para UWP marcadas | `msbuild -version` contesta con un número |
| **Git** | `git --version` contesta |
| **Python 3** | `python --version` contesta con 3.8 o posterior |
| **Tu propia ROM**: `Super Metroid (Japan, USA) (En,Ja).sfc` | En [`DEPENDENCIES.es.md`](DEPENDENCIES.es.md) están su tamaño y su huella |
| **Una Xbox Series X o Series S en modo desarrollador**, con el Device Portal activado en Dev Home | `https://<ip de la consola>:11443` abre en un navegador |

Las órdenes usan dos carpetas. Cámbialas si las tuyas son otras: `C:\sm` para el proyecto del juego y
`C:\supermetroid-decomp-xbox` para este repositorio.

## 1. Las dos copias y los datos del juego

```powershell
git clone https://github.com/jajdp/supermetroid-decomp-xbox.git C:\supermetroid-decomp-xbox
git clone https://github.com/snesrev/sm.git C:\sm
cd C:\sm
git checkout 578f90b
```

Ese commit es contra el que se generó el parche. Uno posterior puede seguir valiendo: el guion del apartado
siguiente lo comprueba y te lo dice antes de escribir nada.

Luego, los datos del juego, que aquí son la propia ROM: este proyecto la lee mientras corre, así que no hay
nada que extraer. Deja una copia con el nombre que busca el juego:

```powershell
copy "<tu ROM>.sfc" C:\sm\sm.smc
```

## 2. Aplicar la receta

```powershell
python C:\supermetroid-decomp-xbox\tools\apply_uwp.py C:\sm
```

Parchea cuatro archivos, copia los seis que el proyecto no tiene y deja dos cosas que **te toca cambiar a ti**:
`Package.appxmanifest`, la identidad del paquete, y `uwp-assets\`, siete mosaicos de color liso para que compile
a la primera ([`ASSETS.es.md`](ASSETS.es.md) explica cómo poner los tuyos). Esas dos no las sobrescribe nunca.

`--check` solo informa, `--revert` lo deshace todo y `--list` explica cada pieza.

Luego, **SDL2 2.26.3, en código fuente**. El SDL2 de escritorio no funciona dentro de una app empaquetada, así que
se compila uno propio. Estas líneas lo descargan y lo dejan donde lo busca el proyecto:

```powershell
curl.exe -L -o "$env:TEMP\SDL2-2.26.3.zip" https://github.com/libsdl-org/SDL/releases/download/release-2.26.3/SDL2-2.26.3.zip
Expand-Archive "$env:TEMP\SDL2-2.26.3.zip" "$env:TEMP\SDL2-2.26.3"
Move-Item "$env:TEMP\SDL2-2.26.3\SDL2-2.26.3" C:\sm\third_party\SDL2
Test-Path C:\sm\third_party\SDL2\VisualC-WinRT\SDL-UWP.vcxproj
```

La última línea tiene que contestar `True`. El zip son 9 437 272 bytes, SHA-256
`3e46df1eb1be30448cf7c7f3fc0991980f0ef867c2412ab7bc925b631e5dc09c`.

## 3. Tu certificado, y tu nombre en el paquete

La consola solo instala paquetes firmados, y acepta uno que firmes tú. El certificado se crea **una sola vez**;
cambia `Tu Nombre` en la primera línea por lo que quieras:

```powershell
$sujeto = "CN=Tu Nombre"
$cert = New-SelfSignedCertificate -Type Custom -Subject $sujeto -KeyUsage DigitalSignature `
  -FriendlyName "UWP dev" -CertStoreLocation "Cert:\CurrentUser\My" `
  -TextExtension @("2.5.29.37={text}1.3.6.1.5.5.7.3.3", "2.5.29.19={text}")
$cert.Thumbprint
```

Escribe la huella, 40 caracteres. Si ya tienes un certificado tuyo, usa ese:
`$cert = Get-ChildItem Cert:\CurrentUser\My | Where-Object Subject -eq "CN=Tu Nombre"`.

Ahora abre `C:\sm\Package.appxmanifest` con un editor de texto y cambia los tres `CHANGE-ME`:

| Dónde | Qué poner |
|---|---|
| `Name="CHANGE-ME-…"` | El nombre interno del paquete: letras, números y guiones, sin espacios |
| `Publisher="CN=CHANGE-ME"` | **Exactamente** el `$sujeto` del certificado, con el `CN=` |
| `<PublisherDisplayName>` | El nombre que ve la gente |

⚠ `Name` y `Publisher` juntos son la forma en que la consola reconoce el juego, y de ellos cuelga su carpeta de
datos, donde viven los datos del juego y tus partidas. Elígelos una vez y no los toques más.

## 4. Compilar, empaquetar y firmar

```powershell
cd C:\sm
msbuild src\sm_uwp.vcxproj /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v143 `
  /p:AppxBundle=Never /p:UapAppxPackageBuildMode=SideloadOnly `
  /p:AppxPackageSigningEnabled=true /p:PackageCertificateThumbprint=$($cert.Thumbprint)
```

MSBuild hace las tres cosas de una vez, SDL2 incluido, en medio minuto más o menos. Dos de esas opciones son las
que se suelen olvidar:

- **`PlatformToolset=v143`**: el proyecto de SDL2 pide las herramientas de Visual Studio 2019 (`v142`), y sin esto
  se detiene con `error MSB8020`.
- **`AppxPackageSigningEnabled` y la huella**: sin ellas MSBuild termina bien, pero el paquete sale **sin firmar** y
  la consola lo rechaza.

El paquete es `C:\sm\src\AppPackages\sm_uwp\sm_uwp_0.1.8.0_x64_Test\sm_uwp_0.1.8.0_x64.msix`. A su lado, en
`Dependencies\x64\`, está `Microsoft.VCLibs.x64.14.00.appx`, que la consola también necesita.

Si cerraste la ventana después del apartado 3, `$cert` está vacía: ejecuta antes la línea `Get-ChildItem` de aquel
apartado.

## 5. Instalarlo y poner los datos del juego

1. En la consola, inicia sesión con un usuario. Si no hay nadie, el paquete se instala y luego no se abre nada.
2. En un navegador, abre el **Device Portal**: `https://<ip de la consola>:11443`, con el usuario y la contraseña de
   Dev Home.
3. **Add** → elige el `.msix` → **Next** → elige `Microsoft.VCLibs.x64.14.00.appx` → **Start**.
4. **Abre el juego una vez y ciérralo.** Todavía no tiene datos, así que solo enseña un mensaje: `unable to load rom`. Esa
   primera vez es la que crea su carpeta de datos.
5. En el portal, **File explorer** → `LocalAppData` → el paquete → `LocalState`, y sube `C:\sm\sm.smc`.
6. Vuelve a abrir el juego.

⚠ **Sube el archivo tal cual, nunca dentro de un `.zip`.** Lo que descomprime el portal queda con permisos que una
app empaquetada no puede abrir, y el juego se comporta como si el archivo no estuviera.

## 6. Cuando algo sale mal

| Lo que ves | Qué es |
|---|---|
| No se reconoce `msbuild` | No es la ventana del apartado 0 |
| `error MSB8020` … `v142` | Falta `/p:PlatformToolset=v143` (apartado 4) |
| No se encuentran los destinos de UWP | No está instalada la carga de trabajo de C++ para UWP (apartado 0) |
| `Could not find file '…\Package.appxmanifest'` | No se ha pasado `apply_uwp.py` por esa copia (apartado 2) |
| Errores de enlazado por símbolos de SDL | No está `third_party\SDL2`, o tiene una carpeta de más (apartado 2) |
| La consola rechaza el paquete | Va sin firmar (apartado 4), o `Publisher` no es letra por letra el sujeto del certificado (apartado 3) |
| Se instala y no se abre nada | No hay nadie con la sesión iniciada en la consola |
| `unable to load rom` | `sm.smc` no está en `LocalState`, o se subió dentro de un zip (apartado 5) |
