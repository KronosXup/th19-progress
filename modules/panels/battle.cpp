#include "scene.h"
Object *Anm::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].other; p; p = p->next) {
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

__forceinline void Object::hide() {
    bool &value = visible;
    value = false;
    for (Link *child = children; child; child = child->next)
        child->object->f_4cb420();
}
void Object::f_4cb420() { hide(); }
void Object::f_4cb450() {
    bool &value = visible;
    value = true;
    for (Link *child = children; child; child = child->next)
        child->object->f_4cb450();
}
__forceinline void Handle::hide() const {
    if (Object *o = animation->lookup(*this))
        o->hide();
}
void Anm::f_4cb710(Object *obj) {
    if (obj) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            f_4cb710(child->object);
    }
}
void Handle::f_4cb3d0() {
    Anm *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            pool->f_4cb710(child->object);
    }
    v = 0;
}
void Scene::f_416c20() {
    left.hide();
    right.hide();
}
void Panel::f_50fc90() {
    for (int i = 0; i < 4; ++i) {
        left[i].hide();
        right[i].hide();
    }
    center.hide();
    for (int i = 0; i < 4; ++i) {
        first[i].hide();
        second[i].hide();
    }
    extra.hide();
    bottom.hide();
    top.hide();
}

__declspec(dllexport) void f_413680() {
    notice.requests[0].id = -1;
    for (int i = 0; i < 90; ++i) {
        auto &c = notice.channels[i];
        c.was_playing = 0;
        if (c.device) {
            unsigned status;
            c.device->status(&status);
            c.was_playing = status & 1;
            c.device->stop();
        }
    }
}
void Notice::f_4bb8d0(int id, int parameter) {
    int lifetime = notice_descriptors[id].lifetime;
    int index = 0;
    for (auto &row : requests) {
        if (row.id < 0)
            break;
        if (row.id == id) {
            if (row.count <= 59) {
                row.values[row.count] = parameter;
                ++row.count;
            }
            return;
        }
        ++index;
    }
    if (index >= 12)
        return;
    if (unsigned(index) >= 12)
        reject_index();
    Request &current = requests[index];
    current.id = id;
    current.values[0] = parameter;
    current.count = 1;
    channels[id].lifetime = lifetime;
}

extern "C" __declspec(dllexport) void show_object(Object *object) {
    if (object)
        object->f_4cb450();
}

extern "C" __declspec(dllexport) void hide_scene_panel() { scene->f_416c20(); }

#include "panels.inl"
