cmake_minimum_required(VERSION 3.24)
project(osc_sim CXX C)
set(CMAKE_CXX_STANDARD 17)
include(FetchContent)
FetchContent_Declare(godot-cpp GIT_REPOSITORY https://github.com/godotengine/godot-cpp.git GIT_TAG godot-4.4-stable GIT_SHALLOW TRUE)
FetchContent_MakeAvailable(godot-cpp)
# TODO: add ../../src/fight/*.c and ../../src/gen/tables_gen.c once the sim no longer needs SDL.
add_library(osc_sim SHARED src/register_types.cpp)
target_link_libraries(osc_sim PRIVATE godot::cpp)
