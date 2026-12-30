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

void Anm::mark(Object *obj) {
    if (obj) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            mark(child->object);
    }
}
void Handle::retire() {
    Anm *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            pool->mark(child->object);
    }
    v = 0;
}

#include "contact.inl"
#include "charge.inl"

#include "polygon.inl"
struct BeamGeometry {
    u8 prefix[0x60];
    Point origin;
    u8 gap[0x78-0x68];
    float heading, extent, thickness;
    __declspec(dllexport) int f_52bbf0(const Point *p,float reach);
};
int BeamGeometry::f_52bbf0(const Point *p,float reach) {
    Point delta{p->x-origin.x,p->y-origin.y};
    float angle=-heading;
    float sn=wave_sin(angle),cs=wave_cos(angle);
    float u=delta.x*cs-delta.y*sn;
    float v=delta.y*cs+delta.x*sn;
    float left=u-reach,right=u+reach,top=v-reach,bottom=v+reach;
    if(left>extent)return 0;
    if(top>thickness/2.f)return 0;
    if(right<0.f)return 0;
    int result=0;
    if(!(-thickness/2.f>bottom)) result=2;
    return result;
}
__declspec(noinline) void f_4d5db0(Point *out,const Point *p,float angle) {
    float sine = wave_sin(angle);
    float cosine = wave_cos(angle);
    const float along = cosine * p->x, across = sine * p->y;
    cosine *= p->y;
    sine *= p->x;
    out->x = along - across;
    out->y = cosine + sine;
}

extern "C" __declspec(dllexport) int beam_query(BeamGeometry *b,const Point *p,float reach) { Point delta{p->x-b->origin.x,p->y-b->origin.y}, result; f_4d5db0(&result,&delta,-b->heading); if(result.x-reach>b->extent||result.y-reach>b->thickness/2.f||result.x+reach<0.f)return 0;return -b->thickness/2.f<=result.y+reach?2:0; }

#include "query.inl"

#include "rectangles.inl"
#include "ellipses.inl"
#include "contact_queries.inl"

#include "aura_route.inl"

#include "zones.inl"
