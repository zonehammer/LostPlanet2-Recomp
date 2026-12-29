<p align="center"><img src="docs/banner.jpg" alt="Lost Planet 2 Recompiled - Project Frostbite, native PC port" width="100%"></p>

# Lost Planet 2 Recompiled

<p align="center">
  <a href="https://ko-fi.com/zonehammer"><img src="docs/ko-fi.svg" alt="Brought back a favourite? These ports are free. If you're having fun, buy me a coffee and help fuel the next one: ko-fi.com/zonehammer" width="100%"></a>
</p>

A native Windows port of **Lost Planet 2** (Xbox 360, 2010, Capcom) made by **static
recompilation**: the game's PowerPC code is translated to C++ and compiled for x64, then run on
a small runtime that plays the part of the console. Graphics and audio use
[Xenia](https://github.com/xenia-project/xenia)'s GPU and audio emulation; the recompiler is
[XenonRecomp](https://github.com/hedge-dev/XenonRecomp).

It is built on the runtime, launcher and tools of
[Stranglehold Recompiled](https://github.com/zonehammer/Stranglehold-recomp),
[Fracture Recompiled](https://github.com/zonehammer/fracture-recomp),
[Dark Sector Recompiled](https://github.com/zonehammer/darksector-recomp),
[Fight Night Champion Recompiled](https://github.com/zonehammer/fightnight-recomp),
[Conan Recompiled](https://github.com/zonehammer/conan-recomp) and
[WET Recompiled](https://github.com/zonehammer/wet-recomp).

**This repository contains no game data.** You need your own copy of Lost Planet 2 for
Xbox 360. The build extracts your disc and generates the C++ on your machine; nothing
derived from the game is ever committed.

## Status

Work in progress, playable from the start of the campaign. It boots, plays its logos and
cutscenes, saves, and runs Episode 1 with sound. The whole campaign has not been played through
yet. [Releases](https://github.com/zonehammer/LostPlanet2-Recomp/releases) have the installer.

Not tested yet: later episodes, split screen, playing on Linux, a handheld PC, and the
`LostPlanet2Setup.exe` installer. Online play is not supported.

### What's new in 0.2.1

- **Controller support is back in the launcher.** The updated launcher in 0.2.0 removed it by accident.
  D-pad or left stick moves, **A** selects, **B** goes back, **LB / RB** change section and **Start** plays.

### What's new in 0.2.0

- **New launcher:** drawn like the game's menus and the F1 menu, with the ring of sections, a help line
  for every option and the arrow keys working throughout. Every setting is where the F1 menu has it.
- **Fits small screens:** the launcher and its windows fit a 1280x720 screen at any Windows scaling.
- Setup has the same colours.

### What's new in 0.1.3

- **Much faster on the processor:** a build that once failed to configure kept that failure's empty
  settings, so the runtime and graphics emulator were built with no compiler optimisation at all. The
  build now always optimises. On the test PC, a busy level with the frame rate uncapped went from 7 FPS
  to over 200.
- **HD texture work kept:** a small animated texture was enlarged again about 150 times a second. Each
  enlarged frame is now kept and reused.

### What's new in 0.1.2

- **Shader cache kept under Proton:** on Linux handhelds such as the ROG Ally, the saved shader cache
  could be thrown away on every launch, so every shader was built again while you played. That cost
  a lot of frame rate in busy areas such as the jungle. It's now kept between launches.
- **Saves written straight to disk,** so quitting or a crash right after an autosave can't cut it short.
  Every save is noted in the log.
- 0.1.1 fixed a memory leak in levels that crashed the game after a few minutes.

## Features

- **Frame rate:** 30 (the original), 40, 60, 120, 144, 165, 240, 360 or your monitor's. The game
  runs at the same speed at every rate. V-Sync with even frame pacing.
- **Resolution:** 720p, 1440p or 4K, in a window or fullscreen, with bilinear, AMD CAS, AMD FSR or
  NVIDIA NIS scaling, FXAA or SMAA, and 16x texture filtering.
- **Field of view:** 60 to 110 degrees (the game's own is 73).
- **Button prompts:** Xbox, PlayStation or keyboard and mouse, changing as you switch device. The
  picture on the controls screens follows.
- **Controllers:** Xbox, PlayStation and others through SDL2, with rumble.
- **Keyboard and mouse:** the mouse turns the camera directly, and every key can be changed.
- **F1 menu and launcher:** made to match the game. Every setting is in both.
- **Cheats:** god mode, infinite ammo, infinite thermal energy and infinite Battle Gauge. Off by
  default, and they can be switched in the middle of a mission.
- **Picture:** brightness, contrast, gamma, colour and five optional screen filters.
- **Saves** are kept in `game\hdd`, with automatic backups and import from Xenia.
- **Achievements** with pop-ups and a list.
- **Languages:** English, German, French, Spanish and Italian.
- A handheld preset, a shader cache, a controller test and a bug report button.

## Installing (Windows 10/11, 64-bit)

1. Download `LostPlanet2Setup.exe` from the
   [latest release](https://github.com/zonehammer/LostPlanet2-Recomp/releases/latest).
2. Run it and choose your own Lost Planet 2 (Xbox 360) disc image. It downloads the build tools and
   builds the game on your PC, so allow about 12 GB of free space and some time.

The installer is new for this game and has not been tried on a clean PC yet. If it fails, build by
hand as below and please report it.

## Building by hand (Windows 10/11, 64-bit)

1. Install [Python 3](https://www.python.org/downloads/) (tick "Add python.exe to PATH"),
   [Git for Windows](https://git-scm.com), CMake and Ninja (`pip install cmake ninja`) and
   the latest **llvm-mingw** release (`llvm-mingw-<date>-ucrt-x86_64.zip` from
   [github.com/mstorsjo/llvm-mingw/releases](https://github.com/mstorsjo/llvm-mingw/releases)),
   unzipped to `C:\` or with its `bin` folder on your `PATH`.
2. Build (about 12 GB of free space):

   ```bat
   git clone https://github.com/zonehammer/LostPlanet2-Recomp.git
   cd LostPlanet2-Recomp
   python tools\build.py --iso "D:\path\to\Lost Planet 2.iso"
   ```

   This fetches the submodules, extracts the disc into `game\extracted`, recompiles
   `default.xex` into `generated\ppc` and builds everything.
3. Run `build\runtime\LostPlanet2Launcher.exe` (settings, then Play) or
   `build\runtime\LostPlanet2Recomp.exe`. Problems: include `lostplanet2.log` (next to the exe).

## How it works

1. `tools/prepare_game.py` extracts the disc into `game/extracted/`.
2. A patched XenonRecomp translates `default.xex` into C++ files in `generated/ppc/`,
   guided by `config/LP2_config.toml` and `config/LP2_switch_tables.toml`
   (`tools/find_jump_tables.py` finds the jump tables, `tools/fix_switch_bounds.py` sizes
   functions whose jump tables run past the analyser's estimate).
3. `runtime/` provides what the console did: guest memory, threads and synchronisation,
   files, input, achievements and the kernel/XAM functions.
4. The GPU commands the game submits run through Xenia's command processor and shader
   translator; XMA audio is decoded by Xenia's decoder and played with XAudio2.

## Credits

- [XenonRecomp](https://github.com/hedge-dev/XenonRecomp) (hedge-dev): the recompiler.
- [Xenia Canary](https://github.com/xenia-canary/xenia-canary): the resolve readback /
  downscale and the reference for host occlusion queries.
- [FNC Reborn](https://github.com/whompay/FNCReborn): fixes carried over from Fight Night
  (vector multiply-add rounding, EDRAM ranges).
- [Xenia](https://github.com/xenia-project/xenia): GPU and audio emulation, and the
  reference for the console's behaviour.
- [SDL2](https://www.libsdl.org/), [Dear ImGui](https://github.com/ocornut/imgui),
  [FFmpeg](https://ffmpeg.org/), [NVIDIA Image Scaling](https://github.com/NVIDIAGameWorks/NVIDIAImageScaling).

## Legal

Lost Planet 2 Recompiled's own code is released under the [MIT licence](LICENSE); the
third-party projects keep their own licences. This project contains no game code or assets and
is intended for people who own a legitimate copy of Lost Planet 2. It is not affiliated with or
endorsed by Capcom. Lost Planet is a trademark of Capcom.
