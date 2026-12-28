<p align="center">
  <img src="docs/banner.png" alt="PC Valley" width="640">
</p>

<p align="center">
  <em>A top-down pixel-art sim about running a PC shop in a small valley.</em>
</p>

<p align="center">
  <a href="#platform-support">Platforms</a> ·
  <a href="#building">Building</a> ·
  <a href="#controls">Controls</a> ·
  <a href="#sound">Sound</a> ·
  <a href="#languages">Languages</a> ·
  <a href="#license">License</a>
</p>

---

## About

PCValley is a farming-and-shop sim. It runs on CatEngine, which shows its start-up screen while the game loads. You build PCs from parts, sell them to customers, fish for
extra money, and decorate your house. The engine, **CatEngine**, is written in C++; the game itself is written in
**VaLang**, a small scripting language (see [`engine/docs/VALANG.md`](engine/docs/VALANG.md)).

Fishing takes a little patience. Hold `E` to charge your cast and let go to throw the line; a stronger cast lands
farther out, where fish bite sooner. Then wait: the float twitches at a nibble, but reel in too early and the line comes
back empty. When it goes under, press `E` quickly to hook the fish, and then reel it in: holding `E` lifts a green bar
and letting go lets it sink, and while the fish stays inside the bar, the catch meter fills. Calm fish such as carp
are easy; the golden koi darts all over the place.

Mars, the cat, wanders the valley, the house and the shop. Feed him a fish you caught, or pet him. The more he
trusts you, the more he does: he rolls over, brings you a fish some mornings, plays with a cat toy if you buy one,
and once he trusts you enough, fishing gets luckier.

Three villagers, Elsa, Oskar and Nina, walk around the valley while the shop is open. Talk to them each day to become
friends; friends come to the shop as customers and leave a tip. Part prices at the supplier change every day, and
the morning message tells you which parts are cheaper or dearer. Repair jobs give a symptom, not the answer: check the
parts you suspect, and each wrong check lowers the fee.

In winter, from 1 December to the end of February by your device's date, it snows in the valley and on the title
screen, and the trees lose their leaves. Flakes land where they fall, and the snow piles up in drifts that spread and
deepen until the valley is white, with snow on the branches and the bushes. The road is laid with stones that stay
clear, and the pond freezes over, so you can walk out on it to the one hole in its middle and fish there, for pike and
arctic char that only bite in winter. Standing in it, press `E` to make a
snowball and `E` again to throw it. It leaves a mark where it lands. Throw it at the villagers walking about and
they'll let you know what they think (and Mars doesn't like being hit either). After winter the snow melts.

At Christmas, from 20 December to 6 January, John and Mars wear Santa hats, and each save gets a Christmas tree to
put up at home. After Christmas the tree is packed away until the next one. To see another day, start the game with
`--date 2026-12-25` (or `--date 2027-02-10` for winter after Christmas). The sprites are drawn by
[`tools/christmas-sprites.py`](tools/christmas-sprites.py) and [`tools/winter-sprites.py`](tools/winter-sprites.py).

To draw sprites in the game's style, see the art guide, [`docs/ART-GUIDE.md`](docs/ART-GUIDE.md).

## Do not pile up my issues because of AI code

All files, fonts, music and assets of this game are made with Claude Opus 5.5. If you are against using AI-coded projects and count this one too, then please leave the issues page if you are not planning to document an actual issue I (and Claude) need to fix. Issues that can't be reproduced or are only 'this is vibecoded' will be closed. If you want to test it out, I will not stop you, but if you want to hate, I will not take your issues seriously unless they are proven real with it documented and tested by me. AI-generated issues and PR's (in a sense where the body and head for one has been written fully by AI) will not be accepted, despite it being absurd from my side. Thanks.

## Platform Support

"Played" means a person has played that build on that system. "CI" means GitHub Actions builds it on every change, and
"runs headless" means it also starts the game without a window there and plays a short recorded session.

| Platform | Download | Status | Tested |
| --- | --- | --- | --- |
| Linux, x86-64 | `PCValley-Linux-x86_64.tar.gz`, `PCValley-x86_64.AppImage` | Supported | Played on Fedora with GNOME (Wayland). CI builds both and runs them headless. |
| Linux, ARM64 (aarch64) | `PCValley-Linux-aarch64.tar.gz`, `PCValley-aarch64.AppImage` | New | CI builds both on ARM and runs them headless. Not played on real ARM hardware yet. |
| Windows, x86-64 | `PCValley-Windows.zip` | Supported | Played on Windows. CI builds it (cross-compiled on Linux) but can't run it. |
| macOS 11 or newer, Intel and Apple Silicon | `PCValley-macOS.zip` (one app for both) | Untested | CI builds it, runs the Intel half headless, and opens its window. The Apple Silicon half is only built. Not played on a real Mac yet. |
| PS4 and PS4 Pro, with homebrew (GoldHEN) | `PCValley-PS4.pkg` | Experimental | Played on a PS4 Pro with GoldHEN: display, controller, sound and saves all work. Not played on a base PS4 yet. CI builds and checks the package. |
| Android 8 or newer, 64-bit phones and tablets | `PCValley-Android.apk` | Experimental | Played on a Pixel 11 Pro with Android 17: display, touch controls, sound and saves work. Not played with a controller or keyboard, or on other devices, yet. CI builds and checks the package. |
| Xbox | none | Not yet | Needs Microsoft's GDK, which runs on Windows only. |

What each platform has:

| | Linux | Windows | macOS | PS4 | Android |
| --- | --- | --- | --- | --- | --- |
| Display | Window or fullscreen, on Wayland or X11 (chosen in Settings > Display) | Window or fullscreen | Window or fullscreen | Full screen, 1080p | Full screen, sideways |
| Keyboard and mouse | Yes, also on Cyrillic layouts | Yes | Yes | No | Touch controls on the screen; keyboards (untested), no mouse |
| Controller | Any the kernel sees as a joystick; Xbox or PlayStation buttons shown by its name | Xbox-style pads (XInput), shown with Xbox buttons | Xbox, PlayStation and other pads (Game Controller) | The DualShock 4 | Controllers that Android supports (untested) |
| Sound | PulseAudio or PipeWire, when `libpulse-simple` is installed | Yes | Yes | Yes | Yes |
| Saves and settings | `~/.pcvalley` | Beside the `.exe` | `~/.pcvalley` | `/data/pcvalley`, reachable by FTP | In the app's own storage; uninstalling the app deletes them |
| Icon | In the window; in the app menu after `--add-to-menu` | In the `.exe` | In the `.app` | On the home screen | On the home screen, also as a themed icon |
| Quitting | From the game's menus | From the game's menus | From the game's menus, or Cmd+Q | From the PS4's own menu (the PS button) | From the game's menus |

Known limits:
- **macOS:** the app isn't signed with an Apple developer account, so macOS asks for confirmation the first time:
  System Settings > Privacy & Security > Open Anyway.
- **Windows:** PlayStation pads only work if Windows maps them to XInput (for example with Steam running).
- **PS4:** the PS4 reports a crash when a game closes itself, so the game has no Quit there. A console that confirms
  with Circle (as Japanese ones do) still confirms with Cross in the game; this can be changed in Settings >
  Controller.
- **Android:** the package isn't in an app store, so Android asks you to allow installing it. Only touch has
  been tried by a player so far, not a controller or a keyboard.

## Controls

The keys below are the defaults. Change them in **Settings → Controls**. A key that another action
uses is swapped with the old one, so no two actions share a key.

### Keyboard

| Key       | Action                                   |
| --------- | ---------------------------------------- |
| Arrows    | Move, and move through menus             |
| `E`       | Confirm, talk, interact                  |
| `Esc`     | Open the menu (Exit is in there), or go back |
| `F5`      | Save                                     |
| `L`       | Achievements (each save keeps its own)   |
| `F11`     | Toggle fullscreen                        |
| `R` / `Q` | Turn a piece clockwise / counter-clockwise while decorating |

### Gamepad

| Button (Xbox / PlayStation) | Key   |
| --------------------------- | ----- |
| Left stick / D-pad          | Arrows |
| A / Cross                   | `E`   |
| B / Circle                  | `Esc` |
| X / Square                  | `R`   |
| Y / Triangle                | `F5`  |
| LB / L1                     | `Q`   |
| Start / Options             | `L` (achievements) |

The buttons can be changed in Settings > Controller. RB / R1 and Back / the touchpad are free to use there.
Holding the D-pad or the stick in a direction scrolls lists. **Hold to scroll** on the same page sets how fast: Off,
Slow, Normal or Fast.

Gamepads work on Linux (kernel joystick), Windows (Xbox-style controllers through XInput), macOS (Game Controller) and
the PS4.
On Android they should work too, but nobody has tried one yet.
On Windows, plug a controller in before or after starting the game; it's picked up within about
two seconds.

### Touch (Android)

- **Walking:** push the joystick in the bottom left corner. A small push walks slowly.
- **Doing things:** a button at the bottom right says what you can do where you stand, such as BUY PARTS or SLEEP.
- **Achievements:** the trophy at the top right, beside MENU.
- **Menus:** tap a row, and drag long lists. BACK closes the menu.
- **Messages:** tap anywhere.
- **Fishing:** hold a finger anywhere on the screen to charge the cast and let go to throw it, tap when a fish bites,
  and hold to lift the green bar while you reel it in. LEAVE is at the top left.

- **Building PCs:** drag parts from the tray onto the case, or tap them. Drag a part off the case to take it out.
- **Decorating:** drag furniture to move it. Tap a piece to turn it. A red outline means it doesn't fit there.

Settings > Controller > **Touch controls** can show a gamepad on the screen instead: the D-pad on the left, and A, B, X,
Y, LB and Start on the right, which do what the table above says. The touch controls hide while you use a controller or a keyboard.

Android's Back button or gesture works as `Esc`. The game saves by itself when you leave the app while playing.

## Building

Clone with its submodules, so the engine is included:

```sh
git clone --recurse-submodules https://github.com/PCValley/PCValley.git
```

If you already cloned without it, run `git submodule update --init --recursive`.

The engine, CatEngine, lives in [`engine/`](engine/), which is a git submodule of
[`PCValley/CatEngine`](https://github.com/PCValley/CatEngine). It builds as a library with its own
[`CMakeLists.txt`](engine/CMakeLists.txt), and the game in the root folder builds against it. To build
a different game on the engine, see [`engine/docs/REUSING.md`](engine/docs/REUSING.md).

You need **CMake 3.16** or later and a **C++17** compiler.

### Linux

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
./build/pcvalley
```

Optional libraries are found automatically: X11 and Wayland for windows, libpng for PNG sprites,
and libpulse-simple for sound. Debug builds (`-DCMAKE_BUILD_TYPE=Debug`) print a stack trace when
the game crashes.

To get the game in the applications menu, with its icon in the menu and the taskbar, run
`packaging/add-to-menu.sh` after building (`--remove` takes it out again). The Linux download has the same
script next to the program.

`tools/package-appimage.sh` packs the game into one file, `dist/PCValley-x86_64.AppImage` (`PCValley-aarch64.AppImage`
on 64-bit ARM), which runs on most Linux systems without installing anything. Make it executable and start it. `--add-to-menu` and `--remove-from-menu` manage
its menu entry; run `--add-to-menu` again after moving the file.

### macOS

You need the Xcode command line tools and CMake. The game runs on macOS 11 and later.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
open build/PCValley.app
```

`tools/package-macos.sh` builds the app for both Intel and Apple Silicon and writes `dist/PCValley-macOS.zip`. It only
runs on a Mac, because the window needs Apple's SDK. The app isn't signed with an Apple developer account, so macOS
asks for confirmation the first time: System Settings > Privacy & Security > Open Anyway.

### Windows

Pick one toolchain.

**Visual Studio 2022** (Community is free):

```bat
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release
```

The program is `build\Release\pcvalley.exe`.

**MinGW-w64** (from MSYS2, in the MINGW64 shell):

```sh
cmake -S . -B build -G "MinGW Makefiles" -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

The program is `build\pcvalley.exe`. This build links statically, so it needs no DLLs.

#### Running the Windows build

The game data is the `game` folder next to this README. The program looks for `game` beside the
`.exe` first, then one folder up. If the `.exe` is somewhere else, start it with:

```bat
pcvalley.exe --game "C:\path\to\PCValley\game"
```

Settings and saves live beside the `.exe` (`settings.txt` and `Saves\`), so the game folder moves
as one unit.

#### Packaging a test build

`tools/package-windows.sh` cross-compiles the game on Linux with zig and writes
`dist/PCValley-Windows.zip`: the `.exe`, the `game` folder and a short readme for players. The first
run downloads zig with pip, so it needs internet access.

### PS4 (experimental)

For a PS4 or PS4 Pro with homebrew enabled, such as with GoldHEN. `tools/package-ps4.sh` builds the game on Linux with
the [OpenOrbis PS4 toolchain](https://github.com/OpenOrbis/OpenOrbis-PS4-Toolchain) and writes `dist/PCValley-PS4.pkg`.
It needs clang, lld, git and the .NET SDK 8 or newer; the first run downloads the toolchain (about 160 MB).

Copy the `.pkg` to the console (for example by GoldHEN's FTP server, to `/data/pkg`) and install it with GoldHEN's
Package Installer. The game is played with the controller. Saves and settings go to `/data/pcvalley`, which FTP can
reach too.

Players can also get it from the Homebrew Store (4.7 or newer) by adding
`https://pcvalley.github.io/PCValley-PS4-Store/APPS.json` as a source: see
[PCValley-PS4-Store](https://github.com/PCValley/PCValley-PS4-Store), which publishes each new release there. The game
reads the same list when it starts, and the title screen says when a newer version is out; the player then reinstalls it
from the store. Settings > About > Check for updates turns that off.

### Android (experimental)

For 64-bit phones and tablets with Android 8 or newer. `tools/package-android.sh` builds `dist/PCValley-Android.apk`
without Gradle. It needs a JDK (11 or newer), CMake, zip and the Android SDK, in `$ANDROID_HOME` or `~/Android/Sdk`,
with these parts:

```sh
sdkmanager "ndk;29.0.14206865" "platforms;android-36" "build-tools;36.0.0"
```

To install the package, open it on the phone, or turn on USB debugging and run
`adb install -r dist/PCValley-Android.apk`.

Android only updates an app when the new package is signed with the same key. The script signs with a test key that it
makes on your computer, so your package can't update one from the releases page: uninstall that one first, which deletes
its saves. `--release` signs with the project's release key, which isn't in this repository.

### Developer build

Add `-DPCVALLEY_DEV_BUILD=ON` to show the developer warning and the on-screen debug line.

## Sound

The music and sound effects are chiptune, made by the engine's own synth
([`engine/src/audio`](engine/src/audio)), so there are no sound files to ship. The songs and
effects are defined in [`game/scripts/sound.va`](game/scripts/sound.va). Each place has its own song (the valley,
the house, the shop and the cave), and menus opened during a game keep the place's song playing. The title screen
and jail have their own.

- **Linux:** plays through PulseAudio (or PipeWire) when `libpulse-simple` is installed.
- **Windows:** plays through the built-in wave output.
- **macOS:** plays through Core Audio.
- **PS4:** plays through the console's main audio output.
- **Android:** plays through AAudio, and stops while you are in another app.
- **Settings:** music, sound effects and Mars's meows can each be switched on or off.

## Languages

English, German, Danish, Swedish, Norwegian (Bokmål and Nynorsk), Icelandic, Spanish, French, Latvian, Lithuanian,
Finnish, Estonian, Polish, Ukrainian, Belarusian, Russian, Serbian, Bosnian and Interslavic (in Latin and Cyrillic).
The language is chosen on first launch and can be changed in Settings.

## Fonts

Settings has two text sizes: **Classic** (5×7 pixels, the default) and **Large** (8×11 pixels).

The large font is generated from *Noto Sans Mono Bold* by The Noto Project Authors, under the
SIL Open Font License 1.1 ([`engine/docs/FONT-LICENSE-OFL.txt`](engine/docs/FONT-LICENSE-OFL.txt)). To regenerate
[`engine/src/render/LargeFont.inc`](engine/src/render/LargeFont.inc), run
[`engine/tools/make-large-font.py`](engine/tools/make-large-font.py) (it needs Pillow).

## License

PCValley is free software, licensed under the **GNU Lesser General Public License, version 3 or
later** (LGPL-3.0-or-later). See [`LICENSE`](LICENSE) (the LGPL) and [`COPYING`](COPYING) (the GPL
it refers to).

Third-party files keep their own notices. For example, [`engine/protocols/xdg-shell.xml`](engine/protocols/xdg-shell.xml)
is MIT licensed.

Some objects, such as the Companion Cube and Wheatley (named here as "Moron Core") are originally trademarks of Valve Corporation, and are still owned by their respective owners. Valve Corporation does not officially approve the use of their characters here, and does not endorse nor sponsor this game.
