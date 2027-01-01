#pragma once
struct ReplayGrid {int x,y;};
struct ReplaySatellite {
    u8 prefix[0x100];int reset;u8 tail[0x24];
};
struct AvatarMotion {
    u8 beforeCenter[0x68c];Vec center;int grid_x,grid_y;
    u8 beforeSatellites[0x700-0x6a0];ReplaySatellite a[10],b[12];
    int focused;
    u8 beforeHistory[0x212c-0x2074];ReplayGrid history[33];
    __declspec(noinline) void resetReplaySatellites(int);
    // Separate genuine player reconstruction dependency 5483D0. Not recovered in this study.
    void rebuildReplayState(int);
};
static_assert(sizeof(ReplaySatellite)==0x128&&__builtin_offsetof(AvatarMotion,a)==0x700&&__builtin_offsetof(AvatarMotion,focused)==0x2070&&__builtin_offsetof(AvatarMotion,history)==0x212c);
