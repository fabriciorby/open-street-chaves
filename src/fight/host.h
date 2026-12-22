/* Services the fight simulation needs from its host (art loading, audio, logging).
 * The simulation (src/fight, src/gen, core/config, screens/arcade stage choice) calls
 * only these; the SDL game implements them in data/sim_host.c and another host
 * (the Godot extension) provides its own. */
#ifndef OSC_HOST_H
#define OSC_HOST_H

#include "game.h"

bool osc_host_load_fighter_art(osc_game *g, int slot, int char_id);   /* slot 1 or 2 */
bool osc_host_load_stage(osc_game *g, int stage);
void osc_host_play_sound(osc_game *g, int idx);
void osc_host_play_voice(osc_game *g, int char_id, int variant);      /* victory line a (0) or b (1) */
void osc_host_play_music(osc_game *g, int n);
void osc_host_tick_audio(void);
int  osc_host_fx_sprite_count(const osc_game *g);
void osc_host_log_fight(const osc_game *g, int char1, int char2, int stage);
void osc_host_log_spawn(const osc_game *g, const osc_effect *e, int type, int variant, int owner, double x, double y);

#endif
