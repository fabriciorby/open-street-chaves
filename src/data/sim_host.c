/* SDL implementation of the simulation host services (fight/host.h). */
#include <stdio.h>

#include "fight/host.h"
#include "data/assets.h"
#include "data/exetext.h"

bool osc_host_load_fighter_art(osc_game *g, int slot, int char_id)
{
    char rel[64], path[1200];
    osc_image img;
    osc_strip_free(&g->assets.strips[slot - 1]);
    snprintf(rel, sizeof rel, "Lutadores/C%02d.bmp", char_id);
    load_path(path, sizeof path, g->data_dir, rel);
    if (!osc_bmp_load(path, true, &img)) return false;
    bool ok = osc_strip_build(g->ren, &img, &g->assets.strips[slot - 1]);
    osc_image_free(&img);
    return ok;
}

bool osc_host_load_stage(osc_game *g, int stage) { return osc_load_stage(g, stage); }

void osc_host_play_sound(osc_game *g, int idx)
{
    if (idx >= 0 && idx < g->assets.n_sounds && g->assets.sounds[idx].buf) osc_audio_play(&g->assets.sounds[idx]);
}

void osc_host_play_voice(osc_game *g, int char_id, int variant)
{
    const osc_wav *v = &g->assets.voices[char_id][variant];
    if (v->buf) osc_audio_play(v);
}

void osc_host_play_music(osc_game *g, int n) { osc_play_music(g, n); }
void osc_host_tick_audio(void) { osc_audio_update(); }
int osc_host_fx_sprite_count(const osc_game *g) { return g->assets.n_fx_tex; }

void osc_host_log_fight(const osc_game *g, int char1, int char2, int stage)
{
    SDL_Log("fight %d: %s vs %s at %s", g->fight.fight_no, osc_text(OSC_MEMO_NOMES, char1, g->settings.lang),
            osc_text(OSC_MEMO_NOMES, char2, g->settings.lang), osc_text(OSC_MEMO_CENARIOS, stage - 1, g->settings.lang));
}

void osc_host_log_spawn(const osc_game *g, const osc_effect *e, int type, int variant, int owner, double x, double y)
{
    if (SDL_getenv("OSC_DEBUG")) SDL_Log("spawn fx type %d var %d owner %d at %.0f,%.0f speed %d dmg %d box %d,%d,%d,%d tick %u", type, variant, owner, x, y, e->speed, e->damage, e->hb_l, e->hb_t, e->hb_r, e->hb_b, g->fight.tick);
}
