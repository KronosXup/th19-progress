// The manager maintains a separate pending node in addition to the four nested cursors.
void EnemyManager::f_50bdb0(Enemy *e) {
    if (current == &e->link)
        current = e->link.next;
    e->link.unlink();
    if (!(e->flags & 0x40000))
        --active;
}
Item *PickupList::f_521b70(const Point *p, float radius) {
    float best = radius * radius;
    auto *node = nodes.first();
    Item *found = nullptr;
    while (node) {
        auto *current = node;
        node = nodes.next();
        Item *obj = current->item;
        if (obj->active) {
            float dy = obj->at.y - p->y;
            float dx = obj->at.x - p->x;
            float d2 = dx * dx + dy * dy;
            if (d2 < best) {
                best = d2;
                found = obj;
            }
        }
    }
    nodes.finish();
    return found;
}
EffectRef *EffectList::f_54fad0(unsigned key) {
    if (!key)
        return nullptr;
    for (auto *p = nodes.first(); p; p = nodes.next()) {
        if (p->item->id == key) {
            nodes.finish();
            return p->item;
        }
    }
    nodes.finish();
    return nullptr;
}
extern "C" __declspec(dllexport) Item *closest_item(PickupList *q, const Point *pos, float radius) {
    return q->f_521b70(pos, radius);
}
