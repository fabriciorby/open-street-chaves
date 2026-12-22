# Remaster (Godot 4, 2.5D, realistic)

Direction (decided with Fabricio, 2026-12-22): professional-grade remaster in
Godot 4, 3D characters and stages on a 2D fighting plane (2.5D), realistic
look, in the spirit of the recent Mortal Kombat games. Work starts in this
folder; it may move to its own repository later.

## Architecture

- `extension/`: GDExtension (C++, godot-cpp) exposing the fight simulation
  from `../src/fight` (C, 28 ms fixed tick, deterministic) as the node `OscSim`.
  Godot only renders, plays audio and draws UI; it never decides hits.
- `godot/`: the Godot project (scenes, shaders, UI, audio buses).
- `art/`: source art (Blender, textures). Keep large binaries out of git
  (use Git LFS or an external store) and record every license in `CREDITS.md`.

## Build and smoke test (Linux)

    cmake -S remaster/extension -B /tmp/extbuild -G Ninja -DCMAKE_BUILD_TYPE=Release
    cmake --build /tmp/extbuild
    cp /tmp/extbuild/libosc_sim.so remaster/godot/bin/libosc_sim.linux.x86_64.so
    godot --headless --path remaster/godot --import
    godot --headless --path remaster/godot -s scenes/smoke_test.gd

The simulation compiles from `../src/fight` against the SDL *headers* only
(no SDL linking); art, audio and logging go through `src/fight/host.h`, which
`extension/src/host.cpp` stubs for Godot.

## Next steps

1. Move the fight state out of `game.h` so the extension no longer needs SDL headers.
2. Expose effects (projectiles), hit events and sound events to Godot.
3. Vertical slice: 2 fighters and 1 stage in 3D, driven by the sim, with placeholder meshes first.
4. Define the state to animation mapping (original states and frames to
   skeletal animation clips) so new animations keep the original timings.

## Status

Verified (Godot 4.4.1, Linux): the extension loads, `OscSim` starts a
fight and runs 600 ticks. No rendering yet.

`scenes/main.tscn` is a placeholder 3D view (capsules) driven by the sim. P1: arrows
plus Z X C V. Screenshot under Xvfb:
`xvfb-run -a godot --path remaster/godot --rendering-driver opengl3 -- --demo --shot=out.png`.

## Mannequin rig (placeholder character)

`art/tools/make_mannequin.py` builds a neutral humanoid with an armature and 10 clips
(idle, walk, punch, kick, crouch, jump, block, hit, down, taunt) and exports
`godot/models/mannequin.glb`:

    python3 -m venv /tmp/bpyenv && /tmp/bpyenv/bin/pip install bpy
    /tmp/bpyenv/bin/python -I remaster/art/tools/make_mannequin.py remaster/godot/models/mannequin.glb

`main.gd` maps sim states to clips (`_clip_for`). Attack states are not mapped one by one
yet (any attacking state plays punch or kick). A real character replaces the mannequin by
swapping the model and keeping the same bone and clip names.

## How to play (macOS or Linux)

1. Install Godot 4.4 and CMake (+ Ninja and a C/C++ compiler; on a Mac: `brew install godot cmake ninja`, Xcode command line tools).
2. Build the extension and copy it into the project:

       cmake -S remaster/extension -B build-ext -G Ninja -DCMAKE_BUILD_TYPE=Release
       cmake --build build-ext
       # Linux:  cp build-ext/libosc_sim.so    remaster/godot/bin/libosc_sim.linux.x86_64.so
       # macOS:  cp build-ext/libosc_sim.dylib remaster/godot/bin/libosc_sim.macos.dylib

3. Open `remaster/godot` in Godot and press F5 (or `godot --path remaster/godot`).
4. P1: arrows to move, Z X C V for the four buttons. P2 is the CPU.

The macOS path is not tested yet (only Linux was).
