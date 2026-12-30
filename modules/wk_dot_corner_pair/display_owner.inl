DrawItem *Anm::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    DrawItem *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (ChildLink *p = sets[g].first.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (ChildLink *p = sets[g].second.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].occupied) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}

inline DrawItem *Anm::find_now(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    DrawItem *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (ChildLink *p = sets[g].first.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (ChildLink *p = sets[g].second.head; p; p = p->edges.next) {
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
DrawItem *DrawItem::child(int id, int skip) {
    for (auto *p = &children; p; p = p->edges.next) {
        DrawItem *node = p->object;
        if (!node || node == this)
            continue;
        if (node->script_id == id || id == -1) {
            if (!skip)
                return node;
            --skip;
        }
        if (node->children.edges.next) {
            if (auto *found = node->child(id, skip))
                return found;
        }
        if (script_id == -2 && !p->edges.next)
            return p->object;
    }
    return nullptr;
}
DrawItem *Handle::find_child(int id, int skip) {
    Anm *pool = animation;
    if (!pool->lookup(*this)) {
        v = 0;
        return nullptr;
    }
    // A checked handle resolves again in the same stable tree, as in the earlier resolver.
    DrawItem *o = pool->find_now(*this);
    if (!o)
        v = 0;
    return o->child(id, skip);
}

struct OverlayPanel {
    u8 before_icons[0x40];
    Handle left[4], right[4], center;
    Handle first[4], second[4], extra, bottom, top;
    u8 before_layout[0x1a4 - 0x90];
    unsigned layout;
    u8 before_mode[0x1b4 - 0x1a8];
    int side;
    u8 before_position[0x1c8 - 0x1b8];
    Vec position;
    u8 before_value[0x1ec - 0x1d4];
    float value;
    int variant;
    __declspec(dllexport) inline void f_50fe60(DrawItem *target);
};
inline void OverlayPanel::f_50fe60(DrawItem *target) {
    if (auto *o = bottom.find_child(122 + variant, 0)) {
        Vec where;
        o->f_404230(&where);
        where.x *= 2.f / text_scale;
        where.y *= 2.f / text_scale;
        if (side == 1)
            where.x += (o->stretch.x < 1.f ? (o->stretch.x + .125f)*32.f : 32.f) - 8.f;
        else if (side == 0)
            where.x -= 36.f;
        else if (side == 2)
            where.x += (o->stretch.x + .125f)*16.f - 8.f;
        target->world = where;
    } else {
        target->world = position;
    }
}

extern "C" __declspec(dllexport) int __cdecl draw_overlay(DrawItem *target) {
    scene->overlay->f_50fe60(target);
    return 0;
}
