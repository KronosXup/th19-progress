#include "actors.h"
Named *Index::f_40f580(unsigned key, int) {
    for (auto *p = nodes.first(); p; p = nodes.next()) {
        if (p->item->id == key) {
            nodes.finish();
            return p->item;
        }
    }
    nodes.finish();
    return nullptr;
}
template <bool Special> __forceinline Ref *EnemyManager::nearest(Ref *out, const Point *pos, float radius) {
    float best = radius * radius;
    Enemy *saved = nullptr;
    for (auto *p = nodes.first(); p; p = nodes.next()) {
        auto *e = p->item;
        if (e->mask & 0x21)
            continue;
        if constexpr (Special) {
            if (!(e->flags & 0x700000))
                continue;
            if (e->flags & 0x80c00)
                continue;
        } else {
            if (e->flags & 0xc00)
                continue;
        }
        float y = pos->y - e->pos.y;
        float x = pos->x - e->pos.x;
        float distance = x * x + y * y;
        if (distance < best) {
            best = distance;
            saved = e;
        }
    }
    nodes.finish();
    out->id = 0;
    if (saved)
        out->id = saved->id;
    else
        out->id = 0;
    return out;
}
Ref *EnemyManager::f_508420(Ref *out, const Point *p, float r) { return nearest<true>(out, p, r); }
Ref *EnemyManager::f_508530(Ref *out, const Point *p, float r) { return nearest<false>(out, p, r); }
extern "C" __declspec(dllexport) unsigned pick_nearest(EnemyManager *m, const Point *p, float r,
                                                       bool special) {
    Ref result;
    if (special)
        m->f_508420(&result, p, r);
    else
        m->f_508530(&result, p, r);
    return result.id;
}
__declspec(noinline) void f_5083d0(const Point *point, float *x, float *y) {
    int *size = viewport;
    *x = point->x / size[0];
    *y = point->y / size[1];
    if (*x < 0)
        *x = 0;
    if (*y < 0)
        *y = 0;
}
extern "C" __declspec(dllexport) void ratios(const Point *p, float *x, float *y) { f_5083d0(p, x, y); }
void Instance::f_4ed3d0(int minimum, int factor, int) {
    int v = side->stats->value();
    float rate = float(v) / 2500.f;
    float power = float(factor);
    int value_out = int(rate * power);
    amount = value_out;
    if (amount <= minimum)
        amount = minimum;
    auto &scale = side->stats->multiplier;
    scale = bounds::clamp(scale, 0, 200);
    amount = amount * scale / 100;
}
int Instance::f_4ed4a0(int which) {
    side_index = which;
    side = &sides[which];
    age.restart();
    flags = 0;
    side->status->expire();
    ++side->enemies->count;
    position = side->player->position;
    return 0;
}
int Instance::f_4ed580() {
    auto &line = charge;
    line.initial = amount;
    line.pending = 0;
    line.strength = side->stats->value();
    line.start = 0;
    line.elapsed.restart();
    return 0;
}
bool Gate::f_4ed6d0() {
    int &n = side->stats->remaining;
    n = bounds::clamp(n, 0, 10);
    if (n <= 0)
        return false;
    if (state == 1)
        return false;
    if (!scene || scene->screen)
        return false;
    if (!side->enemies)
        return false;
    if (!side->enemies->active)
        return false;
    return true;
}
const char *Enemy::f_508630() {
    int i = 0;
    for (; i < 8; i++)
        if (phases[i].hp >= 0 && phases[i].time > 0)
            break;
    if (i == 8)
        return nullptr;
    Phase &p = phases[i];
    if (flags & 0x80) {
        const int left = p.time - timer.current;
        int seconds = left / 60;
        int hundredths = (left % 60) * 100 / 60;
        if (seconds > 99) {
            seconds = 99;
            hundredths = 99;
        }
        scene->clocks[index].seconds = seconds;
        scene->clocks[index].hundredths = hundredths;
    }
    if (timer.current < p.time)
        return nullptr;
    hp = p.hp;
    p.hp = -1;
    timer.restart();
    flags |= 0x100;
    if (side->status->flags & 8) {
        if ((side->status->flags & 9) == 9) {
            flags &= ~0x100u;
            side->stats->award(bonus);
        }
    } else {
        side->status->flags |= 0x80;
        side->status->expire();
        side->enemies->delay = 0;
    }
    bonus = 0;
    return p.timeout_action;
}
const char *Enemy::f_508850() {
    remaining = hp;
    limit = 0;
    for (unsigned i = 0; i < 8; i++) {

        if (phases[i].hp < 0)
            continue;
        remaining = remaining - phases[i].hp;
        limit = phases[i].hp;
        if (hp > phases[i].hp)
            return nullptr;
        if (bonus) {
            round_number = bounds::clamp(round_number, 0, 999);
            if (round == round_number) {
                side->stats->award(bonus);
                bonus = 0;
            }
        }
        hp = phases[i].hp;
        phases[i].hp = -1;
        timer.restart();
        flags &= ~0x100u;
        return phases[i].health_action;
    }
    return nullptr;
}

#include "queries.inl"

#include "traverse.inl"

#include "steer.inl"

#include "rng.h"
#include "stream.inl"
#include "decision_math.inl"
#include "adjacent.inl"
#include "decision.inl"
