#include "area_platform.h"
// These calls cross the module boundary. The isolated ABI tests identify each
// endpoint and enter the original client with the verified arguments.
int DropView::erase_rect(const Vec *, const Vec *, float, int, int) {
    __fastfail(8);
    return 0;
}
void ScreenFlash::initialize() { __fastfail(8); }
void ScreenFlash::register_tasks(int, int, int, int, int, int) { __fastfail(8); }

FieldShot *DropView::erase_at(const Vec *,float,int,int,int) { __fastfail(8); return nullptr; }

FieldShot *DropView::erase_sector(const Vec *,float,float,int,int,int,int) { __fastfail(8); return nullptr; }
