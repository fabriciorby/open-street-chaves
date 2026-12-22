cmake_minimum_required(VERSION 3.24)
project(osc_sim CXX C)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_C_STANDARD 17)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
include(FetchContent)

FetchContent_Declare(godot-cpp GIT_REPOSITORY https://github.com/godotengine/godot-cpp.git GIT_TAG godot-4.4-stable GIT_SHALLOW TRUE)
FetchContent_MakeAvailable(godot-cpp)

# The simulation only needs the SDL *headers* (types in game.h); it never links SDL.
FetchContent_Declare(SDL3 GIT_REPOSITORY https://github.com/libsdl-org/SDL.git GIT_TAG release-3.2.0 GIT_SHALLOW TRUE)
FetchContent_GetProperties(SDL3)
if(NOT sdl3_POPULATED)
  FetchContent_Populate(SDL3)
endif()

set(SRC ${CMAKE_CURRENT_LIST_DIR}/../../src)
add_library(osc_sim_core STATIC
  ${SRC}/fight/combat.c ${SRC}/fight/commands.c ${SRC}/fight/cpu.c ${SRC}/fight/effects.c
  ${SRC}/fight/fight.c ${SRC}/fight/fighter.c ${SRC}/fight/selector.c ${SRC}/fight/stage.c
  ${SRC}/gen/tables_gen.c ${SRC}/screens/arcade.c)
target_include_directories(osc_sim_core PUBLIC ${SRC} ${sdl3_SOURCE_DIR}/include)

add_library(osc_sim SHARED src/register_types.cpp src/osc_sim.cpp src/host.cpp)
target_link_libraries(osc_sim PRIVATE godot::cpp osc_sim_core)
