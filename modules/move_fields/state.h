#pragma once
struct Vec {
    float x, y, z;
};
struct Pair {
    float value;
    unsigned code;
};
struct Track {
    Pair data[10];
    unsigned other;
};
struct Scene {
    unsigned char prefix[0x32c];
    Track sides[2];
    __declspec(noinline) void f_40fb30(int side, int slot, float value, unsigned code);
};
static_assert(sizeof(Track) == 0x54);
extern "C" Scene *scene;
