# Xbox Series X|S port plan

Status: draft. Nothing here is built yet. The user has an ID@Xbox platform account, so this covers the
engine and game work, and the certification and store steps that follow.

Written for: the PCValley team. Read `engine/docs/REUSING.md` first for the engine's layout.

## 1. Goal and order of work

1. Run PCValley on a Series S in Developer Mode, installed from a package sideloaded from a Windows PC.
2. Pass certification.
3. Publish to the store.

Dev Mode is only a test target. It doesn't publish anything, and while the console is in Dev Mode it can't run
retail games, so keep a second console for everything else. Series S comes first because it has the tighter
memory budget. Series X is the same binary with a bigger display.

## 2. Requirements we have to meet

These come from Microsoft's documentation; re-check them before each milestone, because they change.

- Developer Mode needs a Partner Center developer account: https://learn.microsoft.com/windows/uwp/xbox-apps/devkit-activation
- Certification (XRs) covers suspend and resume, controller disconnects, save data, launch and exit, and
  age ratings: https://learn.microsoft.com/en-us/gaming/gdk/docs/store/policies/console/certification-requirements
- Packages come from the Microsoft Game Development Kit (GDK) on Windows, and the package identity must match
  the Partner Center Game Setup identity page: https://learn.microsoft.com/en-us/gaming/gdk/docs/features/common/packaging/overviews/packaging-getting-started-for-console
- Publishing to consoles goes through the managed-creator flow: https://devdocs.xbox.com/publishing/game-publishing/publishing-processes/managed-creators/overview

Practical consequences for us:

- The GDK builds with MSVC on Windows. The current Linux build with zig can't produce an Xbox package, so a
  Windows PC with Visual Studio and the GDK is a hard requirement for the port.
- Everything that touches the OS has to go behind the platform layer.

## 3. What the engine has now

- `engine/src/platform/Platform.h` defines the `Platform` interface: `poll`, `present`, `windowSize`,
  `toggleFullscreen`, and `fixedStep`. X11, Wayland, Win32 and Headless each implement it.
- Audio: `engine/src/audio/AudioOutput.cpp` plays through PulseAudio on Linux, and there is a Windows path.
- Settings and saves: `configDirectory()` in `engine/src/core/Settings.cpp` returns `~/.pcvalley` on Linux and
  the exe's folder on Windows. Saves live in `saves/` (or `Saves/` on Windows) under that folder.
- Gamepad: `engine/src/platform/Gamepad.cpp` reads Linux joysticks (`PCVALLEY_JOYSTICK`) and XInput on Windows.
  Button names are prefixed `pad:`, and `Input::padStyle` already knows about Xbox glyphs.
- `configDirectory()` already has an Android placeholder, so the pattern for a new platform exists.

## 4. Engine changes

### 4.1 Platform backend (new file `engine/src/platform/Xbox.cpp`)

- Initialise the GDK runtime at start-up and shut it down on exit.
- Create the frame target. The software canvas is copied to a GPU texture and presented each frame.
  Fullscreen is the only mode. `toggleFullscreen` does nothing.
- `windowSize` returns the display's mode, scaled to the 480x270 design canvas by `zoomFor`.
- Suspend and resume: pause the game when suspended, and save on suspend if a game is in progress.
- Quit: the exit path must go through the platform so the GDK can finish cleanly.
- Add the backend to `createWindowPlatform` behind a new CMake option (`PV_XBOX`). Build it instead of X11,
  Wayland and Win32 when that option is on.

### 4.2 Input (`Gamepad.cpp`, `Platform.h`)

- Read controllers through GameInput. Keep the `pad:` prefix so the existing action mapping works unchanged.
- Default pad mapping, to be confirmed in play:
  - A → `e` (interact and confirm)
  - B → `esc` (back and menu)
  - D-pad and left stick → arrows
  - Menu / View → `esc` and `f5` (save)
  - LB / RB → `q` / `r` (rotate)
- Keyboard keys don't exist on a console. Anything that needs a key (the Controls screen, the key hints) has
  to show the pad glyphs, which `padStyle == "xbox"` already supports.

### 4.3 Storage (`Settings.cpp`, `Host.cpp`, `save.va`)

- Replace the file paths with the GDK's connected-storage or save containers. `read_file`, `write_file`,
  `file_exists`, `list_saves` and `delete_save` need an implementation that goes through the container.
- `settings.txt` and the saves both move there.
- Corrupt or missing data has to fall back to defaults, as it does now.

### 4.4 Audio (`AudioOutput.cpp`)

- Add an XAudio2 path that takes the same mixed samples as the PulseAudio and Windows paths. The synth in
  `Audio.cpp` doesn't change.
- Handle the device being lost or changed during suspend and resume.

### 4.5 Display and layout

- Keep every HUD and menu element inside the title-safe area, about 5% in from each edge, because TVs crop.
  Right-aligned text such as the HUD keys hint and the `DEV` line needs the most care.
- Check the large font on a TV at 1080p and 4K. The design canvas scales up to whole multiples only, so
  black bars are expected.

### 4.6 Game-side (`game/scripts/`)

- The workbench cursor is driven by the arrows. On a stick it should move at an analog speed, and the D-pad
  needs to feel quick enough. This is the biggest controller-only usability risk.
- Gamepad remapping isn't implemented yet. Certification doesn't require it, but a console player will expect
  the default pad layout to be right.
- Menus, dialogs and messages already work from the keyboard-style actions, so they should port without changes.

## 5. Certification checklist (engine and game)

- [ ] Suspend and resume: the game pauses and resumes cleanly, and audio comes back.
- [ ] Controller disconnect and reconnect show a message and pause the game.
- [ ] Save data uses the GDK container, survives a restart, and fails safely when storage is full.
- [ ] Launch to the title screen, then exit cleanly from the menu.
- [ ] Every screen works with the pad only, with no keyboard-only path.
- [ ] Age ratings are submitted through the rating process in Partner Center.
- [ ] Accessibility basics: readable text at 1080p, and the large font option works.
- [ ] Languages in the store listing match the game's language list. Machine-translated or unreviewed languages
      need a decision (see the translation notes).

## 6. Phases

Estimates are rough and assume one developer part-time. Treat them as the order of work, not a schedule.

| Phase | Work | Output |
|---|---|---|
| 0. Setup | Install the GDK on Windows, set up the Partner Center game identity, get Dev Mode working on the Series S | A test Series S and a hello-world package |
| 1. Engine | Platform backend, GameInput, storage, XAudio2, suspend and resume | PCValley boots and plays on the dev kit |
| 2. Controller UI | Pad defaults, glyphs, the workbench cursor, safe-area pass | Every screen works without a keyboard |
| 3. Certification | Work through the checklist, package, sideload and test on a second console | A package that could pass certification |
| 4. Store | Submit through Partner Center, age ratings, store listing, review | Released (or rejected with notes to fix) |

## 7. Risks

- No Xbox hardware or GDK on the current machine. Phase 0 is blocked until both are available.
- The engine is written against Linux and Windows APIs. The Xbox backend is new code that nothing else
  tests, so plan for debugging time on the device.
- Certification has rules we have not read in full yet. Read the complete XR list before Phase 2 ends.
- Unreviewed translations. The store listing shows the languages, so either review them or ship only the ones
  that are reviewed.

## 8. Decisions

Decided:

1. **Platform:** Xbox Series S only for the first release. Series X is out of scope for now.
2. **Input:** controller only on Xbox. The Controls screen (rebinding) and the keyboard hints are hidden on
   that platform, and every screen must work with the pad alone. Keyboard support stays on Linux and Windows.
3. **Languages:** the game ships all of its languages (English plus fourteen others). The store description
   and listing text are in English and Russian only, since those are the two we can review ourselves.

Still open:

4. Target date for the first Dev Mode build.

## 9. What changes because of these decisions

- Phase 2 gets smaller: no keyboard-only paths to hide beyond the Controls screen, and the key hints on Xbox
  show pad glyphs only.
- Gamepad remapping is still not needed for certification, but pad-only means the default layout has to be
  right on the first try.
- The language picker on Xbox lists every language. Before release, each language gets the checks in
  `tools/check-translations.py` and a rendering pass (see the translation notes), and anything that fails is
  fixed or hidden.
- Store listing text (title, description, keywords) is written in English and Russian only.
