#pragma once
struct Motion {
    Vec position,base;
    float speed,heading,radius,increment,axis,ratio,phase,drag;
    Vec delta;
    unsigned flags;
    __declspec(noinline) Motion *reset() noexcept;
    __declspec(noinline) void update();
    __declspec(noinline) void advance();
    inline float step(float value) const {
        float s=value*game_speed.rate;
        return s-s*drag;
    }
};
