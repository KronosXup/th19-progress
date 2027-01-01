#include <cmath>
// Screen coordinates are finite. The active raster path rounds ties to the even pixel.
namespace raster {
inline float pixel(float n) { return std::nearbyint(n)-.5f; }
inline u8 channel128(unsigned a,unsigned b) { unsigned c=(a*b)>>7; if(c>=256)c=255; return u8(c); }
inline u8 channel255(unsigned a,unsigned b) { return u8(a*b/255); }
inline float maximum(float x, float y) { return x > y ? x : y; }
inline float minimum(float x, float y) { return x < y ? x : y; }
}
int Manager::submit(Object *item, int flags) {
    using namespace raster;
    StageVertex *v = quad_vertices;
    for (int i = 0; i < 4; ++i) {
        v[i].x += clip.x;
        v[i].y += clip.y;
    }
    for (int i = 0; i < 4; ++i) {
        v[i].x += offset.x;
        v[i].y += offset.y;
    }
    if (flags & 1) {
        v[3].y = v[2].y = pixel(v[2].y);
        v[1].y = v[0].y = pixel(v[0].y);
        v[3].x = v[1].x = pixel(v[1].x);
        v[2].x = v[0].x = pixel(v[0].x);
    }
    for (int i = 0; i < 4; ++i)
        item->corners[i] = v[i];

    v[0].u = item->x0 + item->scroll.x;
    v[0].v = item->y0 + item->scroll.y;
    v[1].u = (item->x1 - item->x0) * item->pivot.x + v[0].u;
    v[1].v = item->scroll.y + item->y0_copy;
    v[2].u = item->scroll.x + item->x0_copy;
    v[2].v = (item->y1 - item->y0) * item->pivot.y + v[0].v;
    v[3].u = (item->x1_copy - item->x0_copy) * item->pivot.x + v[2].u;
    v[3].v = (item->y1_copy - item->y0_copy) * item->pivot.y + v[1].v;

    const CameraViewport &view = graphics.active->main;
    float right=maximum(v[3].x, maximum(v[2].x, maximum(v[0].x, v[1].x)));
    float bottom=maximum(v[3].y, maximum(v[2].y, maximum(v[0].y, v[1].y)));
    float left=minimum(v[3].x, minimum(v[2].x, minimum(v[0].x, v[1].x)));
    float top=minimum(v[3].y, minimum(v[2].y, minimum(v[0].y, v[1].y)));
    if (float(view.x) > right || float(view.y) > bottom ||
        left > float(view.x + view.width) || top > float(view.y + view.height))
        return 0;

    int texture_id = animation->resources[item->other_file]->entries[item->index].texture;
    if (cached_bank != texture_id) {
        cached_bank = texture_id;
        flush();
        graphics.device->SetTexture(0, f_405030(cached_bank));
    }
    if (stage2 != 1) {
        flush();
        stage2 = 1;
    }
    bool flatColorReady=false;
    u32 flatColor=0;
    if(!(flags&2))switch(item->g[0]) {
        case 0: case 1: {
            Credit::Color c{item->g[0]==0?item->primary_color:item->secondary_color};
            if((item->flags&0x100000)&&item->related){
                Credit::Color otherRelated{item->related->resolved};
                c.parts.r=channel128(c.parts.r,otherRelated.parts.r);
                c.parts.g=channel128(c.parts.g,otherRelated.parts.g);
                c.parts.b=channel128(c.parts.b,otherRelated.parts.b);
                c.parts.a=channel128(c.parts.a,otherRelated.parts.a);
            }
            item->resolved=c.packed;
            if(has_tint){
                Credit::Color otherGlobal{multiplier};
                c.parts.r=channel128(c.parts.r,otherGlobal.parts.r);
                c.parts.g=channel128(c.parts.g,otherGlobal.parts.g);
                c.parts.b=channel128(c.parts.b,otherGlobal.parts.b);
                c.parts.a=channel128(c.parts.a,otherGlobal.parts.a);
            }
            flatColor=c.packed;flatColorReady=true;
            break;
        }
        case 2: case 3: {
            Credit::Color a{item->primary_color},b{item->secondary_color};
            if(has_tint){
                Credit::Color t{multiplier};
                a.parts.r=channel128(a.parts.r,t.parts.r);
                a.parts.g=channel128(a.parts.g,t.parts.g);
                a.parts.b=channel128(a.parts.b,t.parts.b);
                a.parts.a=channel128(a.parts.a,t.parts.a);
                b.parts.r=channel128(b.parts.r,t.parts.r);
                b.parts.g=channel128(b.parts.g,t.parts.g);
                b.parts.b=channel128(b.parts.b,t.parts.b);
                b.parts.a=channel128(b.parts.a,t.parts.a);
            }
            v[0].color=a.packed;v[3].color=b.packed;
            if(item->g[0]==2){v[1].color=b.packed;v[2].color=a.packed;}
            else{v[1].color=a.packed;v[2].color=b.packed;}
            break;
        }
        case 4: {
            Credit::Color c{item->primary_color};
            Credit::Color otherInitial{item->secondary_color};
            c.parts.r=channel255(c.parts.r,otherInitial.parts.r);
            c.parts.g=channel255(c.parts.g,otherInitial.parts.g);
            c.parts.b=channel255(c.parts.b,otherInitial.parts.b);
            c.parts.a=channel255(c.parts.a,otherInitial.parts.a);
            if((item->flags&0x100000)&&item->related){
                Credit::Color otherRelated{item->related->resolved};
                c.parts.r=channel128(c.parts.r,otherRelated.parts.r);
                c.parts.g=channel128(c.parts.g,otherRelated.parts.g);
                c.parts.b=channel128(c.parts.b,otherRelated.parts.b);
                c.parts.a=channel128(c.parts.a,otherRelated.parts.a);
            }
            item->resolved=c.packed;
            if(has_tint){
                Credit::Color otherGlobal{multiplier};
                c.parts.r=channel128(c.parts.r,otherGlobal.parts.r);
                c.parts.g=channel128(c.parts.g,otherGlobal.parts.g);
                c.parts.b=channel128(c.parts.b,otherGlobal.parts.b);
                c.parts.a=channel128(c.parts.a,otherGlobal.parts.a);
            }
            flatColor=c.packed;flatColorReady=true;
            break;
        }
    }
    if(flatColorReady)for(unsigned corner : {0u,1u,3u,2u})v[corner].color=flatColor;
    f_4c9dc0(item);
    apply_stage(item->style_index == 3 ? 3 : 0);
    f_4c92d0(v);
    return 0;
}
int Manager::f_4c92d0(const StageVertex *quad) {
    if (reinterpret_cast<unsigned>(current+6)>=reinterpret_cast<unsigned>(&current))
        return 1;
    memcpy(current,quad,3*sizeof(StageVertex));
    memcpy(current+3,quad+1,3*sizeof(StageVertex));
    current+=6;
    ++batchCount;
    return 0;
}

Texture *Manager::f_405030(int id) {
    int bank=id>>8;
    return resources.at(bank)->targets[id & 255].texture;
}

int Manager::f_4c8700(Object *p) { f_4c8780(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 0); }
int Manager::f_4c8740(Object *p) { f_4c8780(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 0); }
int Manager::f_4c8cb0(Object *p) { f_4c8d30(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 0); }
int Manager::f_4c8cf0(Object *p) { f_4c8d30(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 1); }

