struct TrailVertex {
    Vec position;
    unsigned color;
    float u, v;
};
static_assert(sizeof(TrailVertex) == 24);
struct Trail {
    TrailVertex vertices[32];
    Vec points[16];
    u8 next[0x400-0x3c0];
    float angle;
    Clock time;
};
static_assert(sizeof(Trail)==0x418);
inline float trail_outward(Rng &stream, float amplitude) {
    return float(stream.next()) / (float(stream.range) - 1.f) * amplitude;
}
inline float trail_centered(Rng &stream, float amplitude) {
    return (float(stream.next()) / (float(stream.range) / 2.f - 1.f) - 1.f) * amplitude;
}
__declspec(dllexport) int __cdecl f_4db170(DrawItem *object) {
    auto *trail = reinterpret_cast<Trail *>(object->vertices);
    auto *edge = trail->vertices;
    if (trail->time.current % 4 == 0) {
        for (int i = 15; i > 0; --i)
            trail->points[i] = trail->points[i - 1];
        if (trail->points[0].x >= 3.f)
            trail->points[0].x -= trail_outward(rng4, .1f);
        else if (trail->points[0].x <= 0.f)
            trail->points[0].x += trail_outward(rng4, .1f);
        else
            trail->points[0].x += trail_centered(rng4, .1f);
    }
    const float step = 1.f / 16.f;
    Vec point(0.f, 0.f, 0.f);
    float width = 0.f;
    for (int i = 0; i < 16; ++i) {
        edge->color = 0x80ffffffu;
        edge->position.x = point.x + width;
        edge->position.y = point.y;
        edge->position.z = point.z;
        edge->u = 0.f;
        edge->v = float(i) * step;
        ++edge;
        edge->color = 0x80ffffffu;
        edge->position.x = point.x - width;
        edge->position.y = point.y;
        edge->position.z = point.z;
        edge->u = 1.f;
        edge->v = float(i) * step;
        ++edge;
        if (width < 8.f)
            width += 2.f;
        point += trail->points[i];
    }
    auto *v = trail->vertices;
    v[30].color = 0x00ffffffu;
    v[31].color = 0x00ffffffu;
    v[28].color = 0x50ffffffu;
    v[29].color = 0x50ffffffu;
    v[26].color = 0xb0ffffffu;
    v[0].color = 0x00ffffffu;
    v[1].color = 0x00ffffffu;
    v[15].color = 0x00ffffffu;
    v[10].color = 0x00ffffffu;
    v[24].color = 0x00ffffffu;
    v[3].color = 0x00ffffffu;
    v[12].color = 0x00ffffffu;
    v[27].color = 0x00ffffffu;
    trail->time++;
    return 0;
}
int Anm::draw_ribbon(DrawItem *item, TrailVertex *points, int n) {
    if (!item->enabled || !item->visible)
        return -1;
    if (count)
        support_4ca360();
    if (!(item->flags & 1))
        graphics.support_534cb0();
    else
        graphics.support_534c70();

    const auto &identity = unit_matrix;
    item->base = identity;
    item->size_dirty = 0;
    item->rendered = item->base;
    item->rendered.element[0] *= item->stretch.x * item->secondary_scale.x;
    item->rendered.element[5] *= item->stretch.y * item->secondary_scale.y;
    Matrix rotation;
    if (item->angle.x != 0.0) {
        rotate_x(&rotation, item->angle.x);
        matrix_product(&item->rendered, &item->rendered, &rotation);
    }
    if (item->angle.y != 0.0) {
        rotate_y(&rotation, item->angle.y);
        matrix_product(&item->rendered, &item->rendered, &rotation);
    }
    if (item->angle.z != 0.0) {
        rotate_z(&rotation, item->angle.z);
        matrix_product(&item->rendered, &item->rendered, &rotation);
    }
    item->rotate_dirty = 0;
    Matrix world = item->rendered;
    world.element[12] = item->world.x + item->pos.x + item->offset.x;
    if (!item->viewport && !item->related)
    {
        const float shift = float(field_bounds.x);
        world.element[12] += shift;
    }
    world.element[13] = item->world.y + item->pos.y + item->offset.y;
    world.element[14] = item->world.z + item->pos.z + item->offset.z;
    graphics.device->SetTransform(256, &world);

    support_4c9dc0(item);
    auto *material = &animation->resources[item->bank]->materials[item->index];
    const int id = material->texture;
    if (cached_bank != id) {
        cached_bank = id;
        auto *device = graphics.device;
        device->SetTexture(0, support_405030(id));
    }
    // Both comparisons in 1.10c read the horizontal scroll field.
    if (cached_texture != material || item->scroll_u != 0.f || item->scroll_u != 0.f ||
        item->scale_u != 1.f || item->scale_v != 1.f) {
        cached_texture = material;
        Matrix uv = item->texture_matrix;
        uv.element[8] = item->uv[0].u + item->scroll_u;
        uv.element[9] = item->uv[0].v + item->scroll_v;
        uv.element[0] *= item->scale_u;
        uv.element[5] *= item->scale_v;
        graphics.device->SetTransform(16, &uv);
    }
    apply_stage(1);
    if (stage2 != 5) {
        graphics.device->SetFVF(0x142);
        graphics.device->SetTextureStageState(0, 6, 0);
        graphics.device->SetTextureStageState(0, 3, 0);
        stage2 = 5;
    }
    graphics.device->DrawPrimitiveUP(5, n - 2, points, sizeof(TrailVertex));
    return 0;
}
template<int Points> inline int submit_ribbon_state(DrawItem *item) {
    auto *points = reinterpret_cast<TrailVertex *>(item->vertices);
    if (graphics.field28 != 1) {
        animation->support_4ca360();
        graphics.field28 = 1;
        graphics.device->SetRenderState(28, 1);
    }
    graphics.device->SetRenderState(14, 0);
    animation->draw_ribbon(item, points, Points);
    if (graphics.field28 != 0) {
        animation->support_4ca360();
        graphics.field28 = 0;
        graphics.device->SetRenderState(28, 0);
    }
    if (graphics.field14 != 1) {
        animation->support_4ca360();
        graphics.field14 = 1;
        graphics.device->SetRenderState(14, 1);
    }
    return 0;
}
__declspec(dllexport) int __cdecl f_4db450(DrawItem *item) { return submit_ribbon_state<32>(item); }
__declspec(dllexport) int __cdecl f_4dca10(DrawItem *item) { return submit_ribbon_state<80>(item); }
extern "C" {
__declspec(dllexport) int __cdecl release_trail_6(DrawItem *) { return 0; }
__declspec(dllexport) int __cdecl idle_action_5(DrawItem *, int) { return 0; }
}

struct RibbonHandlers {
    int (__cdecl *update)(DrawItem *);
    int (__cdecl *draw)(DrawItem *);
    int (__cdecl *release)(DrawItem *);
};
extern "C" __declspec(dllexport) const RibbonHandlers ribbon_handlers = {
    f_4db170, f_4db450, release_trail_6
};
