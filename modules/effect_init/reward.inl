#include "draw.h"
#include "bounded.h"
void RewardPool::award(const Vec *at) {
    progress += rate;
    while (progress >= 100) {
        const float pi = 3.1415927410125732f;
        const float width = (pi / 180.f) * 10.f;
        float sample = float(rng1.next()) / (float(rng1.range) / 2.f - 1.f) - 1.f;
        issue(9, at, -1, sample * width - pi / 2.f, 2.f, 0, 0, -1);
        progress -= 100;
    }
}

extern "C" __declspec(dllexport) void award_at(RewardPool *pool, const Position *value) {
    pool->award(&value->at);
}
