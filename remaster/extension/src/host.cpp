// Godot-side implementation of the simulation host services (src/fight/host.h).
// Art and audio live in Godot, so these only keep the simulation state consistent.
extern "C" {
#include "fight/host.h"
#include "fight/fight.h"

bool osc_host_load_fighter_art(osc_game *, int, int) { return true; }
bool osc_host_load_stage(osc_game *g, int stage) { osc_stage_setup(g, stage); return true; }
void osc_host_play_sound(osc_game *, int) {}
void osc_host_play_voice(osc_game *, int, int) {}
void osc_host_play_music(osc_game *, int) {}
void osc_host_tick_audio(void) {}
int osc_host_fx_sprite_count(const osc_game *) { return OSC_MAX_FX_SPRITES; }
void osc_host_log_fight(const osc_game *, int, int, int) {}
void osc_host_log_spawn(const osc_game *, const osc_effect *, int, int, int, double, double) {}
}
