#include "osc_sim.h"
#include <godot_cpp/core/class_db.hpp>
#include <cstring>

extern "C" {
#include "fight/fight.h"
}

using namespace godot;

OscSim::OscSim() : g_(new osc_game) { std::memset(g_.get(), 0, sizeof(osc_game)); }

bool OscSim::start(int char1, int char2, int stage, bool p2_is_cpu, int seed) {
    std::memset(g_.get(), 0, sizeof(osc_game));
    osc_settings &s = g_->settings;   // FormCreate defaults
    s.level = 4; s.cfg_time_mode = 3; s.cfg_power = 1; s.damage_level = 0.9;
    s.cfg_blood = true; s.rounds_to_win = 2; s.cfg_flash = true;
    s.ai_p2 = p2_is_cpu;
    g_->fight.rng = (uint32_t)seed;
    g_->fight.p[1].human = true;
    g_->fight.p[2].human = !p2_is_cpu;
    return osc_fight_start(g_.get(), char1, char2, stage);
}

void OscSim::tick(int in1, int in2) { osc_fight_tick(g_.get(), (uint8_t)in1, (uint8_t)in2); }

Dictionary OscSim::get_fighter(int player) const {
    Dictionary d;
    if (player < 1 || player > 2) return d;
    const osc_fighter &f = g_->fight.p[player];
    d["char_id"] = f.char_id; d["x"] = f.x; d["y"] = f.y;
    d["state"] = f.state; d["frame"] = f.frame; d["facing"] = f.facing;
    d["health"] = f.health; d["meter"] = f.meter; d["stocks"] = f.stocks;
    d["wins"] = f.wins; d["in_air"] = f.in_air; d["blocking"] = f.blocking;
    d["attacking"] = f.attacking; d["hits"] = f.hits;
    d["hurt_box"] = Rect2i(f.hurt_l, f.hurt_t, f.hurt_r - f.hurt_l, f.hurt_b - f.hurt_t);
    d["hit_box"] = Rect2i(f.hit_l, f.hit_t, f.hit_r - f.hit_l, f.hit_b - f.hit_t);
    return d;
}

Dictionary OscSim::get_state() const {
    Dictionary d;
    d["tick"] = (int)g_->fight.tick; d["timer"] = g_->fight.timer_sec;
    d["round"] = g_->fight.round_no; d["stage"] = g_->fight.stage_id;
    d["cam_x"] = g_->fight.cam_x; d["cam_y"] = g_->fight.cam_y;
    d["match_over"] = g_->flow.match_over;
    return d;
}

void OscSim::_bind_methods() {
    ClassDB::bind_method(D_METHOD("start", "char1", "char2", "stage", "p2_is_cpu", "seed"), &OscSim::start);
    ClassDB::bind_method(D_METHOD("tick", "in1", "in2"), &OscSim::tick);
    ClassDB::bind_method(D_METHOD("get_fighter", "player"), &OscSim::get_fighter);
    ClassDB::bind_method(D_METHOD("get_state"), &OscSim::get_state);
}
