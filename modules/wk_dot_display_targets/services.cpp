#include "graphics.h"
#include "checks.h"
extern "C" {int _fltused;Graphics graphics;Anm *animation;}
extern "C" {TintVertex grid_colors[4]={{{0.f,0.f,0.f},0xffffffffu,0.f,0.f},{{0.f,0.f,0.f},0xffffffffu,0.f,0.f},{{0.f,0.f,0.f},0xffffffffu,0.f,0.f},{{0.f,0.f,0.f},0xffffffffu,0.f,0.f}};}

extern "C" { WindowSize window_size; float window_scale; }
