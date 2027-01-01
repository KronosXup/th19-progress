__forceinline Object *Manager::find_now(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].first.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].second.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].occupied)
            return nullptr;
        if (slots[index].handle.v != h.v)
            return nullptr;
        return &slots[index];
    }
    return result;
}

static_assert(__builtin_offsetof(CreditQueue, live) == 0x24 &&
              __builtin_offsetof(CreditQueue, pending) == 0x1038 &&
              __builtin_offsetof(CreditQueue, side) == 0x9038 && sizeof(CreditRow) == 32);
using EffectInit = int(__cdecl *)(Object *, const Position *, int);
struct Spec {
    short bank, script;
    EffectInit init;
    unsigned update, prepare, release, notify, signal, hit;
};
static_assert(sizeof(Spec) == 32);
extern "C" const Spec effect_table[7] = {
    {2, 0, nullptr, 1, 1, 1, 1, 0, 0}, // unimplemented effect, rejected at entry
    {0, 0, support_4d9880, 2, 2, 2, 2, 1, 1}, {0, 0, support_4daaf0, 3, 3, 3, 3, 0, 0},
    {0, 0, support_4da930, 3, 3, 3, 3, 0, 0}, {0, 0, support_4dc010, 5, 7, 4, 4, 0, 0},
    {0, 0, support_4dc510, 6, 8, 5, 5, 0, 0}, {0, 0, support_4dafd0, 7, 9, 6, 6, 0, 0}};
Handle *CreditQueue::instantiate(Handle *out, int kind, const Credit *value, Object *existing) {
    if (kind < 1 || kind > 6)
        Script::unsupported();
    const auto &e = effect_table[kind];
    out->v = 0;
    if (e.script < 0)
        return out;
    if (!existing) {
        Handle tmp;
        *out = *banks[e.bank]->support_405530(&tmp, 0, e.script, side, 0);
        existing = animation->find_now(*out);
        if (!existing)
            Script::unsupported();
    }
    if (e.init)
        e.init(existing, value, side);
    existing->update = e.update;
    existing->prepare = e.prepare;
    existing->release_channel = e.release;
    existing->notify_channel = e.notify;
    existing->on_signal = e.signal;
    existing->on_hit = e.hit;
    return out;
}
int CreditQueue::support_505da0() {
    Manager *m = animation;
    m->pool = side;
    for (int i = 0; i < 1024; i++) {
        auto &h = live[i];
        if (!m->lookup(h))
            h.v = 0;
    }
    for (int i = 0; i < 1024; i++) {
        if (pending[i].state < 0)
            continue;
        if (pending[i].delay <= 0) {
            Handle h;
            instantiate(&h, pending[i].state, &pending[i].copy, pending[i].existing);
            pending[i].state = -1;
        } else
            pending[i].delay--;
    }
    return 1;
}
