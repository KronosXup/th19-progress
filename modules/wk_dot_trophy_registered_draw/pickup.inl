__forceinline RewardNode *RewardList::first() {
    if (scan[depth]) {
        ++depth;
        if (depth >= 4)
            depth = 3;
    }
    auto *p = head.next;
    if (p)
        scan[depth] = p->next;
    else
        scan[depth] = nullptr;
    return p;
}
__forceinline RewardNode *RewardList::next() {
    auto *p = scan[depth];
    if (p)
        scan[depth] = p->next;
    return p;
}
__forceinline void RewardList::end() {
    scan[depth] = nullptr;
    if (depth > 0)
        --depth;
}

void Manager::flag_tree(Object *obj) {
    if (obj) {
        obj->state = 1;
        for (Link *child = obj->children().edges.next; child; child = child->edges.next)
            flag_tree(child->object);
    }
}
void Handle::dispose() {
    Manager *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        obj->state = 1;
        for (Link *child = obj->children().edges.next; child; child = child->edges.next)
            pool->flag_tree(child->object);
    }
    v = 0;
}
void RewardList::push(RewardNode *n) { attach(n); }
void RewardEntry::support_5208e0() {
    state = 0;
    effect.dispose();
    if (owner)
        owner->erase(this);
    else
        unlink_edges();
    home->attach(this);
}
int RewardEntry::support_520960() {
    Handle effect_id;
    if (kind == 4 || kind == 6 || kind == 15 || kind == 5 || kind == 7 || kind == 16 || kind == 17 ||
        kind == 19 || kind == 18) {
        Bank *b = side->panel->effects;
        b->support_4cb960(&effect_id, b->number, 94, &pos, 0.f, -1, 0, nullptr);
        if (kind == 4 || kind == 5)
            notice.enqueue(74, 0);
        else
            notice.enqueue(48, 0);
    } else if (kind == 1 || kind == 2) {
        Bank *b = side->panel->effects;
        b->support_4cb960(&effect_id, b->number, 94, &pos, 0.f, -1, 0, nullptr);
        if (notice_index >= 0)
            notice.enqueue(notice_index, 0);
    }
    return 0;
}
int RewardEntry::support_520a60() {
    state = 2;
    side->view->items->install(&first_vm, item_patterns[kind][0]);
    second_vm.position = -1;
    second_vm.active = 0;
    return 0;
}
RewardEntry *RewardPool::support_521b70(const RewardPoint *at, float radius) {
    float best = radius * radius;
    auto *p = live.first();
    RewardEntry *found = nullptr;
    while (p) {
        auto *current = p;
        p = live.next();
        auto *item = static_cast<RewardEntry *>(current->value);
        if (item->state) {
            float dy = item->pos.y - at->y;
            float dx = item->pos.x - at->x;
            float d = dx * dx + dy * dy;
            if (d < best) {
                best = d;
                found = item;
            }
        }
    }
    live.end();
    return found;
}
extern "C" __declspec(dllexport) RewardEntry *closest_reward(RewardPool *pool, const RewardPoint *p,
                                                             float r) {
    return pool->support_521b70(p, r);
}
int RewardPool::submit(int upper) {
    animation->choose_layer(upper == 1 ? 12 : 6, player);
    auto *p = live.first();
    while (p) {
        auto *current = p;
        p = live.next();
        auto *item = static_cast<RewardEntry *>(current->value);
        if (item->state && item->first_vm.active && item->flags < 1 && upper) {
            item->first_vm.world = item->pos;
            item->second_vm.world = item->pos;
            if (item->first_vm.pos.y >= -8.f) {
                animation->draw_reward(&item->first_vm);
                item->original = 0;
            } else {
                if (item->second_vm.active) {
                    float fade = item->second_vm.pos.y + 8.f;
                    item->second_vm.pos.y = 8.f;
                    item->second_vm.alpha_value = fade >= 32.f ? 255 : u8(int((fade / 32.f) * 255.f));
                    animation->draw_reward(&item->second_vm);
                }
                item->original = 1;
            }
        }
    }
    live.end();
    return 1;
}
__declspec(dllexport) int __cdecl support_520ad0(RewardPool *pool) {
    if (pause_state && (pause_state->flags & 4))
        return 1;
    return pool->submit(0);
}
__declspec(dllexport) int __cdecl support_520b00(RewardPool *pool) {
    if (pause_state && (pause_state->flags & 4))
        return 1;
    return pool->submit(1);
}
