// Screen coordinates are finite. The active raster path rounds ties to the even pixel.
namespace raster {
inline float pixel(float n) {
    if (n <= -8388608.f || n >= 8388608.f)
        return n - .5f;
    int i = int(n);
    float fraction = n - float(i);
    if (fraction > .5f || (fraction == .5f && (i & 1))) ++i;
    if (fraction < -.5f || (fraction == -.5f && (i & 1))) --i;
    return float(i) - .5f;
}
inline u32 tint(u32 a, u32 b, unsigned scale) {
    u32 value = 0;
    for (int n = 0; n < 32; n += 8) {
        u32 channel = ((a >> n) & 255u) * ((b >> n) & 255u) / scale;
        value |= (channel < 256 ? channel : 255u) << n;
    }
    return value;
}
inline float maximum(float x, float y) { return x > y ? x : y; }
inline float minimum(float x, float y) { return x < y ? x : y; }
}
int Anm::submit(DrawItem *item, int flags) {
    using namespace raster;
    StageVertex *v = quad_vertices;
    for (int i = 0; i < 4; ++i) {
        v[i].x += shake_x;
        v[i].y += shake_y;
    }
    for (int i = 0; i < 4; ++i) {
        v[i].x += offset_x;
        v[i].y += offset_y;
    }
    if (flags & 1) {
        v[3].y = v[2].y = pixel(v[2].y);
        v[1].y = v[0].y = pixel(v[0].y);
        v[3].x = v[1].x = pixel(v[1].x);
        v[2].x = v[0].x = pixel(v[0].x);
    }
    for (int i = 0; i < 4; ++i)
        item->corners[i] = v[i];

    const auto &uv = item->uv;
    v[0].u = uv[0].u + item->scroll_u;
    v[0].v = uv[0].v + item->scroll_v;
    v[1].u = (uv[1].u - uv[0].u) * item->scale_u + v[0].u;
    v[1].v = item->scroll_v + uv[1].v;
    v[2].u = item->scroll_u + uv[2].u;
    v[2].v = (uv[2].v - uv[0].v) * item->scale_v + v[0].v;
    v[3].u = (uv[3].u - uv[2].u) * item->scale_u + v[2].u;
    v[3].v = (uv[3].v - uv[1].v) * item->scale_v + v[1].v;

    const ViewRect &view = graphics.selected->main;
    float right=maximum(v[3].x, maximum(v[2].x, maximum(v[0].x, v[1].x)));
    float bottom=maximum(v[3].y, maximum(v[2].y, maximum(v[0].y, v[1].y)));
    float left=minimum(v[3].x, minimum(v[2].x, minimum(v[0].x, v[1].x)));
    float top=minimum(v[3].y, minimum(v[2].y, minimum(v[0].y, v[1].y)));
    if (float(view.x) > right || float(view.y) > bottom ||
        left > float(view.x + view.width) || top > float(view.y + view.height))
        return 0;

    int texture_id = animation->resources[item->bank]->materials[item->index].texture;
    if (cached_bank != texture_id) {
        cached_bank = texture_id;
        support_4ca360();
        graphics.device->SetTexture(0, support_405030(cached_bank));
    }
    if (stage2 != 1) {
        support_4ca360();
        stage2 = 1;
    }
    unsigned mode = item->gradient;
    if (!(flags & 2) && mode <= 4) {
        u32 a = item->primary, b = item->secondary;
        if (mode == 2 || mode == 3) {
            if (has_tint) {
                a = tint(a, multiplier, 128);
                b = tint(b, multiplier, 128);
            }
            v[0].color = a;
            v[3].color = b;
            v[1].color = mode == 2 ? b : a;
            v[2].color = mode == 2 ? a : b;
        } else {
            u32 c = mode == 4 ? tint(a,b,255) : mode == 0 ? a : b;
            if ((item->flags & 0x100000) && item->related)
                c = tint(c, item->related->resolved, 128);
            item->resolved = c;
            if (has_tint) c = tint(c, multiplier, 128);
            v[0].color = c;
            v[1].color = c;
            v[3].color = c;
            v[2].color = c;
        }
    }
    support_4c9dc0(item);
    apply_stage(item->stage == 3 ? 3 : 0);
    support_4c92d0(v);
    return 0;
}
