#pragma once
struct Vec;
struct FieldShot;
struct DropView {
    FieldShot *erase_at(const Vec *,float,int,int,int);
    int erase_rect(const Vec *, const Vec *, float heading, int option, int behavior);
};
struct ScreenFlash {
    unsigned header[17];
    int side;
    void initialize();
    void register_tasks(int kind, int frames, int first, int second, int spare, int layer);
};
