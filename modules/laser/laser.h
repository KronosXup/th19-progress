#pragma once
struct Laser;
struct LaserController;
struct LaserPool {
    void drop(void *object);
    Laser *infinite(const char *site);
    Laser *beam(const char *site);
    Laser *curve(const char *site);
};
struct LaserSide {
    u8 to_lasers[0x14];
    LaserController *lasers;
    u8 after[60 - 0x18];
};
struct LaserStyle {
    int script;
    int variant[17][5];
};
extern "C" {
extern float game_speed;
extern float *speed_slots[1];
extern LaserPool *laser_pool;
extern LaserSide laser_sides[2];
extern LaserStyle laser_styles[48];
extern const char desc_infinite[], desc_curve[], desc_beam[];
Laser *__stdcall new_line(LaserController *);
}
static_assert(sizeof(LaserSide) == 60 && sizeof(LaserStyle) == 344);
