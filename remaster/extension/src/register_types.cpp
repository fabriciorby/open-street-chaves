#include <godot_cpp/godot.hpp>
#include <godot_cpp/core/defs.hpp>
#include <godot_cpp/core/class_db.hpp>
#include "osc_sim.h"
using namespace godot;

static void init_module(ModuleInitializationLevel level) {
    if (level == MODULE_INITIALIZATION_LEVEL_SCENE) GDREGISTER_CLASS(OscSim);
}
static void term_module(ModuleInitializationLevel) {}

extern "C" GDExtensionBool GDE_EXPORT osc_sim_init(GDExtensionInterfaceGetProcAddress p, GDExtensionClassLibraryPtr l, GDExtensionInitialization *r) {
    GDExtensionBinding::InitObject init(p, l, r);
    init.register_initializer(init_module);
    init.register_terminator(term_module);
    init.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);
    return init.init();
}
