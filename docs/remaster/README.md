# Remaster branch

Long-lived branch for the remaster. `main` stays the faithful port built on the
original sprites. This branch replaces the original assets with new ones.
No original assets are committed; new assets must be original or licensed
(record the license of every file in `docs/remaster/CREDITS.md`).

## Assets to redo (counts from the original game)

| Category | Original folder | Count | Notes |
|---|---|---|---|
| Fighters (sprite strips) | Lutadores | 15 | 24-bit BMP |
| Animations | Animacoes | 78 | |
| Stages | Cenarios | 12 | 640x480-ish backgrounds |
| Effects | Efeitos | 101 | |
| Portraits / faces | Rostos | 45 | |
| Dialogue portraits | Falas | 30 | |
| Sound effects | Sons | 67 | WAV |
| Music | Musicas | 6 | |

## Open points

- Visual style (pixel art HD, hand-drawn, etc.) is still to be decided.
- Asset loader: allow a new asset pack to be selected (e.g. `--pack remaster`) with the same names/layout, so game logic stays shared with `main`.
- Frame timings and hitboxes come from the original spec; new sprites must keep the same frame counts, or the tables must be extended.
