
using u8 = unsigned char;
using u32 = unsigned;
struct Object;
struct Handle {
    u32 v;
    __declspec(dllexport) void dispose();
};
struct SpriteLink {
    Object *object;
    SpriteLink *next;
};
struct Object {
    u8 first_bytes[0x54];
    float scale_x, scale_y;
    u8 prefix[0x454 - 0x5c];
    int interrupt;
    u8 middle[0x4b5 - 0x458];
    bool visible;
    u8 pre_id[0x4d8 - 0x4b6];
    Handle handle;
    u8 after_id[0x540 - 0x4dc];
    SpriteLink *children;
    u8 after_children[0x578 - 0x544];
    int state;
    u8 more[0x604 - 0x57c];
    unsigned action;
    u8 footer[12];
    Vec world;
    u8 tail_bytes[0x644 - 0x620];
    unsigned char active;
    u8 tail[7];
};
struct Lists {
    SpriteLink *head;
    u32 spare;
    SpriteLink *other;
    u8 rest[20];
};
struct Anm {
    u8 first[0x714];
    Lists sets[2];
    // Same handle-index domain as the historical lookup model.
    Object slots[65535];
    __declspec(noinline) Object *lookup(Handle h);
    __declspec(noinline) void mark(Object *object);
};
static_assert(sizeof(Object) == 0x64c && sizeof(Lists) == 32);
static_assert(__builtin_offsetof(Object, handle) == 0x4d8 && __builtin_offsetof(Object, children) == 0x540);
static_assert(__builtin_offsetof(Anm, slots) == 0x754);

extern "C" Anm *animation;
Object *Anm::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (SpriteLink *p = sets[g].head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (SpriteLink *p = sets[g].other; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].active) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}

void Anm::mark(Object *obj) {
    if (obj) {
        int &value = obj->state;
        value = 1;
        for (SpriteLink *child = obj->children; child; child = child->next)
            mark(child->object);
    }
}
void Handle::dispose() {
    Anm *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        int &value = obj->state;
        value = 1;
        for (SpriteLink *child = obj->children; child; child = child->next)
            pool->mark(child->object);
    }
    v = 0;
}
