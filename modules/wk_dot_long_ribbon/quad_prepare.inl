extern "C" {
extern const float anchor_x[3][4], anchor_y[3][4];
extern int view_offsets[4];
}
float wave_sin(float v) { return float(runtime_sin(double(v))); }
float wave_cos(float v) { return float(runtime_cos(double(v))); }
inline void scale_position(Vec &p, float ratio) {
    p.x *= ratio;
    p.y *= ratio;
    p.z *= ratio;
}
inline void rotate_position(Vec &p, float direction) {
    struct Rotation { float sine, cosine; };
    const Rotation basis{wave_sin(direction), wave_cos(direction)};
    const float x = basis.cosine * p.x - basis.sine * p.y;
    const float y = basis.cosine * p.y + basis.sine * p.x;
    p.x = x;
    p.y = y;
}
inline void add_view(Vec &p, const int *origin) {
    p.x += float(origin[0]);
    p.y += float(origin[1]);
}
inline Vec *DrawItem::support_404230(Vec *out) {
    *out = world + pos + offset;
    support_404050(out);
    return out;
}
Vec *DrawItem::support_404050(Vec *p) {
    if (scale == 1 || scale == 3)
        scale_position(*p, text_scale);
    else if (scale == 2 || scale == 4)
        scale_position(*p, text_scale * .5f);
    if (parent && !(flags & 0x100)) {
        if (flags & 2)
            rotate_position(*p, parent->angle.z);
        if (flags & 0x40000) {
            p->x *= parent->stretch.x;
            p->y *= parent->stretch.y;
        }
        Vec v;
        v.x = 0.f;
        v.y = 0.f;
        v.z = 0.f;
        parent->support_404230(&v);
        *p += v;
    } else if (viewport) {
        if (viewport == 1)
            add_view(*p, view_offsets);
        else
            add_view(*p, view_offsets + 2);
    }
    return p;
}

void Anm::support_4c8d30(DrawItem *item, StageVertex *a, StageVertex *b, StageVertex *c, StageVertex *d) {
    const float *sx = anchor_x[item->pivot_x];
    a->x = sx[0]; b->x = sx[1]; c->x = sx[2]; d->x = sx[3];
    const float *sy = anchor_y[item->pivot_y];
    a->y = sy[0]; b->y = sy[1]; c->y = sy[2]; d->y = sy[3];
    a->x *= item->width; b->x *= item->width; c->x *= item->width; d->x *= item->width;
    a->y *= item->height; b->y *= item->height; c->y *= item->height; d->y *= item->height;
    a->x -= item->pivot.x; b->x -= item->pivot.x; c->x -= item->pivot.x; d->x -= item->pivot.x;
    a->y -= item->pivot.y; b->y -= item->pivot.y; c->y -= item->pivot.y; d->y -= item->pivot.y;
    MaterialEntry &entry = animation->resources[item->bank]->materials[item->index];
    a->x += entry.x; b->x += entry.x; c->x += entry.x; d->x += entry.x;
    a->y += entry.y; b->y += entry.y; c->y += entry.y; d->y += entry.y;
    a->x *= entry.sx; b->x *= entry.sx; c->x *= entry.sx; d->x *= entry.sx;
    a->y *= entry.sy; b->y *= entry.sy; c->y *= entry.sy; d->y *= entry.sy;
    if (item->scale == 1 || item->scale == 5) {
        a->x *= text_scale; b->x *= text_scale; c->x *= text_scale; d->x *= text_scale;
        a->y *= text_scale; b->y *= text_scale; c->y *= text_scale; d->y *= text_scale;
    } else if (item->scale == 2 || item->scale == 6) {
        a->x *= text_scale * .5f; b->x *= text_scale * .5f;
        c->x *= text_scale * .5f; d->x *= text_scale * .5f;
        a->y *= text_scale * .5f; b->y *= text_scale * .5f;
        c->y *= text_scale * .5f; d->y *= text_scale * .5f;
    }
    float x = item->secondary_scale.x * item->stretch.x;
    float y = item->secondary_scale.y * item->stretch.y;
    if (item->related && !(item->flags & 0x100)) {
        x *= item->related->secondary_scale.x * item->related->stretch.x;
        y *= item->related->secondary_scale.y * item->related->stretch.y;
    }
    a->x *= x; b->x *= x; c->x *= x; d->x *= x;
    a->y *= y; b->y *= y; c->y *= y; d->y *= y;
    Vec point = {item->pos.x + item->world.x + item->offset.x,
                 item->world.y + item->pos.y + item->offset.y,
                 item->world.z + item->pos.z + item->offset.z};
    item->support_404050(&point);
    a->x += point.x; a->y += point.y; a->z += point.z;
    b->x += point.x; b->y += point.y; b->z += point.z;
    c->x += point.x; c->y += point.y; c->z += point.z;
    d->x += point.x; d->y += point.y; d->z += point.z;
    a->z = b->z = c->z = d->z = item->world.z + item->pos.z + item->offset.z;
}
