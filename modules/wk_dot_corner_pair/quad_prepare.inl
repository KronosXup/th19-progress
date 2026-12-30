void Anm::f_4c8d30(DrawItem *item, Vec *a, Vec *b, Vec *c, Vec *d) {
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
    Vec point;
    item->f_404230(&point);
    a->x += point.x; a->y += point.y; a->z += point.z;
    b->x += point.x; b->y += point.y; b->z += point.z;
    c->x += point.x; c->y += point.y; c->z += point.z;
    d->x += point.x; d->y += point.y; d->z += point.z;
    a->z = b->z = c->z = d->z = item->world.z + item->pos.z + item->offset.z;
}

void Anm::f_4c8780(DrawItem *item, Vec *a, Vec *b, Vec *c, Vec *d) {
    const auto &material = animation->resources[item->bank]->materials[item->index];
    float angle = item->f_404ae0()->z + material.rotation;
    Math::normalize_angle(angle);
    const float sn = float(runtime_sin(angle));
    const float cs = float(runtime_cos(angle));
    const auto &row_x = anchor_x[item->pivot_x];
    float horizontal[4] = {row_x[0], row_x[1], row_x[2], row_x[3]};
    const auto &row_y = anchor_y[item->pivot_y];
    float vertical[4] = {row_y[0], row_y[1], row_y[2], row_y[3]};
    float x[4], y[4];
    for (int i = 0; i < 4; ++i) {
        x[i] = horizontal[i] * item->width;
        y[i] = vertical[i] * item->height;
        horizontal[i] = x[i] - item->pivot.x;
        vertical[i] = y[i] - item->pivot.y;
    }
    for (int i = 0; i < 4; ++i) {
        horizontal[i] = (material.x + horizontal[i]) * material.sx;
        vertical[i] = (material.y + vertical[i]) * material.sy;
    }
    if (item->scale == 1 || item->scale == 5) {
        for (int i = 0; i < 4; ++i) {
            horizontal[i] *= text_scale;
            vertical[i] *= text_scale;
        }
    } else if (item->scale == 2 || item->scale == 6) {
        for (int i = 0; i < 4; ++i) {
            horizontal[i] *= text_scale * .5f;
            vertical[i] *= text_scale * .5f;
        }
    }
    Vec point;
    item->f_404230(&point);
    float sx = item->secondary_scale.x * item->stretch.x;
    float sy = item->secondary_scale.y * item->stretch.y;
    if (item->related && !(item->flags & 0x100)) {
        sx *= item->related->secondary_scale.x * item->related->stretch.x;
        sy *= item->related->secondary_scale.y * item->related->stretch.y;
    }
    for (int i = 0; i < 4; ++i) {
        horizontal[i] *= sx;
        vertical[i] *= sy;
    }
    a->x = horizontal[0] * cs - vertical[0] * sn + point.x;
    a->y = vertical[0] * cs + horizontal[0] * sn + point.y;
    b->x = horizontal[1] * cs - vertical[1] * sn + point.x;
    b->y = vertical[1] * cs + horizontal[1] * sn + point.y;
    c->x = horizontal[2] * cs - vertical[2] * sn + point.x;
    c->y = vertical[2] * cs + horizontal[2] * sn + point.y;
    d->x = horizontal[3] * cs - vertical[3] * sn + point.x;
    d->y = vertical[3] * cs + horizontal[3] * sn + point.y;
    a->z = b->z = c->z = d->z = item->world.z + item->pos.z + item->offset.z;
}

void DrawItem::f_4ca2e0(Vec *out) {
    switch (shape) {
    case 0:
        animation->f_4c8d30(this, out, out+1, out+2, out+3);
        return;
    case 1:
        animation->f_4c8780(this, out, out+1, out+2, out+3);
        return;
    case 2:
    case 3:
        animation->f_4c8d30(this, out, out+1, out+2, out+3);
        break;
    }
}
