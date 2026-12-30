#pragma once
struct CPUInput {
    int enabled;
    u8 other[0x2c0-4];
};
struct CPUScreen {
    u8 before_pool[0x710];
    int pool;
};
extern "C" {
extern CPUInput control_slots[2];
extern CPUScreen *animation;
int __cdecl cpu_run(void *);
void *__cdecl clear_bytes(void*,int,unsigned);
}
