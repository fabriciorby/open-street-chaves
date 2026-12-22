#pragma once
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/typed_array.hpp>
#include <memory>

extern "C" {
#include "game.h"
}

namespace godot {
/* The deterministic fight simulation (28 ms tick) exposed to GDScript. */
class OscSim : public RefCounted {
    GDCLASS(OscSim, RefCounted)
    std::unique_ptr<osc_game> g_;

protected:
    static void _bind_methods();

public:
    OscSim();
    bool start(int char1, int char2, int stage, bool p2_is_cpu, int seed);
    void tick(int in1, int in2);
    Dictionary get_fighter(int player) const;   // player 1 or 2
    Dictionary get_state() const;
    TypedArray<Dictionary> get_effects() const;   // live effect slots (projectiles, sparks, debris)
};
}
