#include "draw.h"
#include "bounded.h"
void RewardPool::support_521c60(const Vec *at) {
    progress += rate;
    while (progress >= 100) {
        const float pi = 3.1415927410125732f;
        const float width = (pi / 180.f) * 10.f;
        float sample = float(rng1.next()) / (float(rng1.range) / 2.f - 1.f) - 1.f;
        issue(9, at, -1, sample * width - pi / 2.f, 2.f, 0, 0, -1);
        progress -= 100;
    }
}
// Requires a positive total weight for the requested or fallback class.
__declspec(dllexport) int __stdcall support_50f1d0(int kind) {
    Table *p = scene->table;
    int id = drop_sides[1].profile->character = bounds::clamp(drop_sides[1].profile->character, 0, 19);
    int weight = 0;
    for (int i = 0; i < p->count; i++) {
        const auto &item = p->items[i];
        if (item.id == id && item.kind == kind)
            weight += item.weight;
    }
    if (!weight) {
        for (int i = 0; i < p->count; i++) {
            const auto &item = p->items[i];
            if (item.id == 19 && item.kind == kind)
                weight += item.weight;
        }
        int k = int(rng1.next() % weight);
        for (int i = 0; i < p->count; i++) {
            const auto &item = p->items[i];
            if (item.id == 19 && item.kind == kind) {
                if (k < item.weight)
                    return i;
                k -= item.weight;
            }
        }
    } else {
        int k = int(rng1.next() % weight);
        for (int i = 0; i < p->count; i++) {
            const auto &item = p->items[i];
            if (item.id == id && item.kind == kind) {
                if (k < item.weight)
                    return i;
                k -= item.weight;
            }
        }
    }
    return 0;
}
