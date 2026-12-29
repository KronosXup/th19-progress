
#pragma once
struct InputBinding {short actions[9];};
static_assert(sizeof(InputBinding)==18);
extern "C" InputBinding default_bindings[5];
