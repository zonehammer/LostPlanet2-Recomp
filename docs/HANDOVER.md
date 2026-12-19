# Lost Planet 2 Recompiled: handover sheet

For the next agent picking this up. Started 18 Dec 2026 from a copy of the Stranglehold repo
(zonehammer/Stranglehold-recomp, version 1.0.1, itself built from Fracture 0.0.4), following
the user's recomp playbook. Nothing is pushed until the user has built and checked it.

## 1. What this is

A native Windows port of **Lost Planet 2** (Xbox 360, Capcom, MT Framework, title ID
`434307ED`), built like the user's other recomps (WET, Conan, Fight Night Champion, Dark
Sector, Fracture, Splatterhouse, NeverDead, Stranglehold):

- XenonRecomp translates the game's PowerPC code to C++ (`generated/ppc`).
- Our runtime supplies the kernel/XAM layer (`runtime/src/kernel`).
- Xenia's GPU and audio code (`thirdparty/xenia`, patched by `patches/`) renders and plays sound.

Naming: LP2 for code and switches (`LP2_*` environment switches, `GAME_LP2`, `lp2::`
namespace), LostPlanet2 for products and files (`LostPlanet2Recomp.exe`,
`LostPlanet2Launcher.exe`, `LostPlanet2Setup.exe`, `lostplanet2.log`, `lostplanet2.ini`).

Carried-over game code: Stranglehold's hooks stay in the tree behind `GAME_JWSH` (now 0) and
compile out, like Fracture's behind `GAME_FR`. Files kept under their old names:
`runtime/src/jwsh_fps.cpp`, `runtime/src/jwsh_mouselook.cpp`, `runtime/src/fr_pause.cpp`,
`runtime/src/kernel/fr_imports.cpp` (generic imports). The rename was mechanical, so a comment
that says "Lost Planet 2" inside a `GAME_JWSH` block (Tequila, Midway, Coalesced.ini, cheats)
really means Stranglehold. Generic blocks turned on for LP2: adaptive_watch forced off and
hidden, the console's startup notifications (xam.cpp).

## 2. User's PC

- Disc image: `G:\LostPlanet2-Recomp\Lost Planet 2 (World) (En,Ja,Fr,De,Es,It,Ko).iso`
- Repo: `G:\LostPlanet2-Recomp\lostplanet2-recomp` -> https://github.com/zonehammer/LostPlanet2-Recomp
  (not pushed yet).
- Extracted disc: `game\extracted` (3114 files, 7.12 GB, game partition at 0xFD90000). Top
  level: `default.xex`, `nativeXenon\` (arcLp2Xml 3.9 GB, arcXmlTmpXbox 1.9 GB, sound, movie,
  sa, KazShader...), `AvatarAssetPack`, `nxeart`, `$SystemUpdate`.
- User's art: `G:\LostPlanet2-Recomp\Icon.jpg`, `Github.jpg`, `image.jpg`.
- Build tools: llvm-mingw at `C:\llvm-mingw-20261020-ucrt-x86_64` (build.py finds it), CMake and
  Ninja from pip.

## 3. default.xex

- Retail encrypted, basic compression. Decrypted image 0x1910000 bytes, base 0x82000000,
  valid MZ/PE (`python tools\xex_unpack.py game\extracted\default.xex game\default`).
- Sections: .rdata 82000600, .pdata 823E6E00 (0x5A070), **.text 82450000 (0x1181368)**,
  eight **.embsec_** code sections 835D1400..83627800, .data 83630000, .tls, .XBMOVIE,
  **.edata 83870000** (the xex exports something), .idata 83880000, .XBLD, .reloc.
- Imports: 260 functions and 13 xboxkrnl variables (VdGlobalDevice, VdGlobalXamDevice,
  KeCertMonitorData, KeDebugMonitorData, VdGpuClockInMHz, VdHSIOCalibrationLock,
  ExThreadObjectType, XboxKrnlVersion, XexExecutableModuleHandle, ExEventObjectType,
  KeTimeStampBundle, XboxHardwareInfo, ExLoadedCommandLine).
- All 260 imports are implemented. The last 35 are in kernel/lp2_imports.cpp, game_imports.cpp,
  content.cpp, xam.cpp and fs.cpp. The game calls five of them in normal play; the rest (disc
  cache driver, invites, online keys) were written from Xenia's source and the callers' code and
  have not been seen running.
- XamShowKeyboardUI opens our own text entry screen (textentry.h, drawn in xenia_bridge.cpp).
  `KEYBOARD` in LP2_AUTOPRESS opens it as a test. Which game screen uses it is not known yet.
- NtSuspendThread works: a thread suspending itself sleeps until resumed, another thread is
  stopped at its next import. A resume that comes just before the sleep is remembered.

## 4. Recompile (phase 3, done)

Config in `config/`:
- Register helpers (unique pattern matches, tools/find_helpers.py): savegprlr 0x827320C0,
  restgprlr 0x82732110, savefpr 0x827327F0, restfpr 0x8273283C, savevmx 0x82733AE0 /
  0x82733B74 (64), restvmx 0x82733D78 / 0x82733E0C (64).
- setjmp 0x82737870 (no direct callers), longjmp 0x82737550 (3 callers): the same MSVC CRT
  code as Stranglehold's, found by its byte pattern.
- Switch tables: **XenonAnalyse finds none** (this compiler puts `slwi` between `lis` and
  `addi`, which its patterns don't allow). All 1147 come from tools/find_jump_tables.py, which
  evaluates each bctr symbolically and checks every target is inside the function. 0 inline
  tables. 2466 other bctr sites are indirect tail calls.
- About 500 functions widened by tools/fix_switch_bounds.py (5 passes). By hand: 0x8326BB68
  runs to 0x8326BD20 (no .pdata there; the analyser split it into overlapping pieces), and
  two "bdzf switches" with no .pdata (`mtctr r3` then a chain of `bdzf`, one per case):
  0x829BA518 (0x4C) and 0x83141088 (0x30).
- Result: 497 generated files (360 MB), no `// ERROR` lines, no unknown instructions, no
  traps, 25 "falls through" tail calls. About 160 words at 0x835D10D0..0x835D1364 (data at the
  end of .text) don't decode; those junk functions are never called.

XenonRecomp patch changes for LP2 (patches/xenonrecomp-lp2.patch, on top of Stranglehold's):
halfword VMX ops (vslh, vsrh, vsrah, vrlh, vspltish, vmaxsh, vminsh, vcmpgtsh[.],
vcmpequh[.], vavguh, vadduhs, record form of vcmpgtuh), vsrab, vaddsbs, vsubuws,
vpkswus[128], vpkshss[128], cror / crorc and ldux. MT Framework uses a lot of 16-bit vector
code (vslh 3473 uses, vsrah 1375). These are written from the PowerPC manual and not yet
checked against Xenia's implementations; check them first if the picture or physics look wrong.

## 5. Next

First boot (18 Dec 2026, local build on the user's PC): presents frames at 30 FPS from the
start, plays the ESRB / Dolby / Soundelux logos, reaches PRESS START and the Campaign menu, and
takes controller input (DualSense through SDL). 23 inline jump tables were added after the
first run hit "Indirect call to 0x82515674" (a table right after its bctr).

Open items seen so far:
- Saves: fixed (XamContentGetCreator / XamContentGetDeviceName in kernel/content.cpp). New save,
  autosave over it and reload after a restart were tested; mission progress was not.
- White picture at resolution_scale 3 (4K): fixed. The game draws the 256x1 colour curve of its
  final pass (PS 24E8F708B0086363) as three line primitives; host lines stay one host pixel thick,
  so at 3x3 the line was in the middle row and the cleared (white) top row was sampled. Lines are
  now expanded to the guest thickness with scaling (PipelineGeometryShader::kLineList in Xenia's
  d3d12/pipeline_cache.cc). Any recomp on this Xenia patch has the same flaw with thin lines.
- LP2_DUMP_RESOLVES=<folder> with LP2_DRAW_TRACE_AT=<s> saves what every resolve of the traced
  frames wrote, to compare two runs step by step (how the above was found).
- Short black frames ("GPU: black frame" in the log) are the game's own menu screen changes:
  each follows a button press between the title and the lobby, none in play. Not a bug.
- The mini-map box is empty at the start of Episode 1 by design (checked by the user).
- Frame rate: the engine's frame timer (sub_82B0FFA0, lp2_fps.cpp) steps the world by real time,
  30 steps a second, so game speed is the same at every rate. The log's "Game clock" line checks
  it every 10 s. The timebase runs at 49.875 MHz, as the console's: the game corrects for that,
  and at a plain 50 it was 0.25% fast.
- Frame pacing: with V-Sync on and a rate that divides the display's, each frame is shown for
  exactly that many refreshes. Present() holds 4 at most, so for 5 to 8 (30 FPS at 240 Hz) the
  frame is presented twice. "screen refreshes [8:299]" in the log = 299 frames shown for 8 each,
  measured by DXGI. Tested in a window on a 240 Hz screen; not in fullscreen or with G-Sync.
- `FPS:n` in LP2_AUTOPRESS changes the frame rate in a test run.
- Field of view (lp2_fov.cpp): the game has no option for it. Cameras keep a vertical angle (play:
  45 degrees, 73 wide at 16:9) and hand out the projection through one virtual function; the
  slider widens the matrix it returns, for play cameras only. Cutscene cameras (vtable 820FB140)
  keep their framing. Not seen yet: a weapon's zoom, riding a VS.
- Test runs reach play with "..., A,UP,A,WAIT:14,A,START,WAIT:3,A,START,WAIT:10": A then START
  skips a scene. The first 25 s after it are the scripted walk. `FOV:n` changes the field of view.

Test runs: `LP2_DUMP_FRAMES=<folder> LP2_DUMP_INTERVAL=5000` dumps the guest output as .ppm.

## 6. Rules from the user

See the playbook: never commit game data or generated code; ask before pushing, before
speculative tests and before long bug chases (30 minutes); one test build at a time with
numbered checks and `set` switches; fetch the logs yourself and copy them aside; full
Command Prompt commands every rebuild; full release notes with every release.

## 7. Credits to keep in the README

XenonRecomp, Xenia / Xenia Canary, FNC Reborn (fixes inherited through Fight Night).
Lost Planet 2 is © Capcom.

## F1 menu navigation

The menu moves the controller's cursor itself (`FeedPad` and `Stop()` in `gpu/xenia_bridge.cpp`): the ring, the
options from top to bottom, then the buttons at the foot. ImGui only moves it inside an open list, a pop-up, a
slider being dragged and the text entry screen. Call `Stop()` after any new control that isn't a `Row...` one,
or the controller can't reach it. `LP2_MENU_TRACE=1` logs "F1 cursor: section / option" on every move; drive it
with `LP2_AUTOPRESS` (`TAP:DOWN:0.3`, `HOLD:DOWN:1`, `MOVE:DOWN:0.15`).

## Launcher

`launcher/menu_ui.h` draws the main window like the F1 menu (GDI+): positions are on a 1920 x 1080 page that `K()`
scales to the window. `BuildControls` in `launcher.cpp` lists the options; each is a control that answers the
messages of a Win32 list, checkbox or slider. `theme.h` has the look of Setup and the smaller windows.
`--snapshot file.png <section> <row>` saves a picture, and `LAUNCHER_TEST_SCREEN=1280x672@150` (work area @ Windows
scaling in percent) makes it lay itself out for that screen.

## Button prompts

`tools/make_prompt_icons.py` draws the Xbox, PlayStation and keyboard / mouse sets into `assets/hd_textures` (our own
drawings at 4x; the table at the top has each icon's texture hash and its size on screen, which differs from the
texture's shape). `prompts.cpp` `ReplaceTexture` swaps them by hash as the GPU loads a texture. The keyboard set is put
together from `layout.txt` and the keys bound at that moment.

- Four families: Icon_360 (menus), PDA_btn_360 (lobby, HUD), sq_btn_360 (My Page), id719_360 (tutorial boards), plus
  ID751 "Y + LT" beside the equipment, ID755 "hold Y" (one a language) and the buttons to mash.
- The game's `_HQ` DXT5 textures are not plain colour: alpha = brightness, green = opacity, red / blue = Cr / Cb
  around 123. `ToHq` converts; draw overlays as normal RGBA.
- Textures with 0x40 in byte 4 of the .tex are packed, so they can't be hashed from the disc. Read them from the running game.
- The option changes at once: `OnFrame` sees the option, the controller or a binding change and calls `RecheckTextures`,
  which marks every replaced texture outdated (`Texture::Lp2Outdate` in the Xenia patch).
- The controls screens' controller picture: `tools/pad_pictures.py` (run by make_prompt_icons.py) draws a PlayStation pad and a
  keyboard and mouse; the Xbox set keeps the game's. Two textures: C_PAD (PDA, 256, squeezed sideways) and ID500_360_PAD
  (title menu, Options > Controls > View Controls, 512). Test routes: in play BACK, RIGHT; main menu RIGHT x4, A, A, X.
- Left as the game has them: the guide button and the split-screen HUD's own copies (ID781 / ID783, packed).
- `LP2_AUTOPRESS` `PROMPTS:n` changes the option in a test run.
- `patches/xenia-lp2.patch` is made from the submodule: every edited file there must keep CRLF endings, or the patch
  doesn't apply.

## Mouse and keyboard

`runtime/src/lp2_mouselook.cpp`: a mid-asm hook (config/LP2_config.toml) at 0x832DD6C4 in `sub_832DD3F8`, the play
camera's steering. f0 / f31 hold this frame's turn rates (radians per frame unit); the mouse's angle is added there, so the
game's up / down limits, zoom slow-down, reticle margin and aim assist still apply. Mode 12 works its own rates out and keeps
the stick. Found from the game's own table names (`CameraSpeedTbl`, read by `sub_832D84B0`).

- Measured: 682 counts at sensitivity 50 should be 45 degrees. The camera turned 45.0 in that frame and settled at 41.4 a frame
  or two later (one big jump; why it settles short isn't known, small movements weren't measured).
- Not tried yet: riding a VS, mounted guns, the scope, a real mouse.
- `LP2_AUTOPRESS` `MOUSE:x:y` feeds mouse counts; `LP2_MOUSE_TRACE=1` logs the camera; `LP2_NO_NATIVE_LOOK=1` turns it off.
- Default keys follow the game's control type A:1 (`keybinds.h`). Settings files without `controls = 2` move every binding that
  is still on its old default to the new one.

## Cheats

`runtime/src/lp2_cheats.cpp` (its header comment has the functions and offsets): god mode, infinite ammo, thermal energy and
Battle Gauge, live, in F1 > Cheats and the launcher. Each overrides the game's one function for that number and only turns away
what is taken from the local players, their VS and its pilot.

- The user tested them (18 Dec 2026) and was happy. Their log shows ammo, thermal energy and the Battle Gauge at work. It has no
  god mode line, so god mode is not confirmed by a log.
- The log says "Cheats: ... at work" the first time each one does something. `LP2_CHEAT_TRACE=1` logs every change.
- `LP2_AUTOPRESS` steps: `CHEATS:n` (1 god, 2 ammo, 4 energy, 8 gauge), `HURT:n`, `SPEND:n`, `GAUGE:n`. Not run yet.

## Pushing

- The local tags v1.0.0 / v1.0.1 and `origin/main` are left over from the Stranglehold copy. Push `main` only, never `--tags`.
- A new override of a guest function needs an empty twin in `ci/stub_ppc/ppc_recomp.0.cpp`, or GitHub's build fails to link.
  Check with a separate build folder: `cmake -S . -B ..\build_ci -G Ninja -DLP2_CI_STUB=ON`.

## Fixed: memory leak in levels (ROG Ally logs of 0.1.0, 2026-12-18)

- Symptom: once in a level, memory fell about 1 MB a frame (Ally: 10 GB to 5 GB in 100 s), then several threads crashed at once.
  It happened on Windows too (private bytes +50 MB/s), so it was ours, not Proton.
- Cause: `Lp2LoadHdTexture` (Xenia patch, d3d12_texture_cache.cc) took pages from the constant buffer pool tagged with
  `GetCurrentSubmission()`, but that pool is reclaimed by *frame* (`frame_completed_`). The submission index is far larger,
  so that page, and every page queued behind it, was never reused: a new 2 MB upload page every couple of frames.
  Fix: tag with `GetCurrentFrame()`. Any request from `GetConstantBufferPool()` must use the frame index.
- After the fix: GPU data in system memory stays at ~110-120 MB through 6 minutes of the user's own Ally input replayed
  (their log's button presses turned into TAP steps), no crash. The crash is taken to be the leak running the Ally out of
  GPU-visible memory; not yet confirmed on the Ally.
- The 10 s performance log now also prints "GPU data in system memory" and "process private memory".
- Editing a file covered by `patches/xenia-lp2.patch`: regenerate the patch right away (git diff of the submodule with
  untracked files added -N, every line CRLF), or the next CMake configure re-applies the old patch and silently undoes it.
- Two Steam virtual pads swap "player 1" many times a second at 4.5-5.8 s in the second Ally log (not looked at).
