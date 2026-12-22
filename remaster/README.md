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

## Next steps

1. Decouple the sim from SDL: `osc_game` mixes the fight with `SDL_Texture` and
   `osc_wav`. Split a header-only-state `osc_sim` (fight, fighters, effects)
   so the extension does not need SDL.
2. Build the extension and expose: `start(char1, char2, stage)`, `tick(in1, in2)`,
   and read-only fighter state (position, state, frame, hitboxes, health).
3. Vertical slice: 2 fighters and 1 stage in 3D, driven by the sim, with
   placeholder meshes first.
4. Define the state to animation mapping (original states and frames to
   skeletal animation clips) so new animations keep the original timings.

## Status

Scaffold only. Nothing here has been built yet.
