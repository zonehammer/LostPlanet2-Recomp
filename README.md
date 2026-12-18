# Lost Planet 2 Recompiled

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

Early work in progress. The game's code recompiles cleanly; the runtime does not boot the
game yet. There is no release.

## Building by hand (Windows 10/11, 64-bit)

1. Install [Python 3](https://www.python.org/downloads/) (tick "Add python.exe to PATH"),
   [Git for Windows](https://git-scm.com), CMake and Ninja (`pip install cmake ninja`) and
   the latest **llvm-mingw** release (`llvm-mingw-<date>-ucrt-x86_64.zip` from
   [github.com/mstorsjo/llvm-mingw/releases](https://github.com/mstorsjo/llvm-mingw/releases)),
   unzipped to `C:\` or with its `bin` folder on your `PATH`.
2. Build (about 20 GB of free space):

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
