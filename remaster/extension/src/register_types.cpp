// Placeholder: registers the OscSim node once the sim is decoupled from SDL.
#include <godot_cpp/godot.hpp>
#include <godot_cpp/core/defs.hpp>
using namespace godot;
extern "C" GDExtensionBool GDE_EXPORT osc_sim_init(GDExtensionInterfaceGetProcAddress p, GDExtensionClassLibraryPtr l, GDExtensionInitialization *r) {
    GDExtensionBinding::InitObject init(p, l, r);
    return init.init();
}
