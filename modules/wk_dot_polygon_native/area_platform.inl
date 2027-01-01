#include "area_platform.h"
// These calls cross the module boundary. The isolated ABI tests identify each
// endpoint and enter the original client with the verified arguments.
void ScreenFlash::initialize() { __fastfail(8); }
void ScreenFlash::register_tasks(int, int, int, int, int, int) { __fastfail(8); }



