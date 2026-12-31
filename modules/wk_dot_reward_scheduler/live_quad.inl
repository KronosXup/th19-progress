extern "C" {extern const float anchor_x[3][4];extern const float anchor_y[3][4];}
void Manager::support_4c8d30(Object *item, Vec *a, Vec *b, Vec *c, Vec *d) {
    const float *sx = anchor_x[item->pivot_x];
    a->x = sx[0]; b->x = sx[1]; c->x = sx[2]; d->x = sx[3];
    const float *sy = anchor_y[item->pivot_y];
    a->y = sy[0]; b->y = sy[1]; c->y = sy[2]; d->y = sy[3];
    a->x *= item->width; b->x *= item->width; c->x *= item->width; d->x *= item->width;
    a->y *= item->height; b->y *= item->height; c->y *= item->height; d->y *= item->height;
    a->x -= item->auxiliary.x; b->x -= item->auxiliary.x; c->x -= item->auxiliary.x; d->x -= item->auxiliary.x;
    a->y -= item->auxiliary.y; b->y -= item->auxiliary.y; c->y -= item->auxiliary.y; d->y -= item->auxiliary.y;
    const Entry &entry = animation->resources[item->file]->entries[item->index];
    a->x += entry.offset_x; b->x += entry.offset_x; c->x += entry.offset_x; d->x += entry.offset_x;
    a->y += entry.offset_y; b->y += entry.offset_y; c->y += entry.offset_y; d->y += entry.offset_y;
    a->x *= entry.scale_x; b->x *= entry.scale_x; c->x *= entry.scale_x; d->x *= entry.scale_x;
    a->y *= entry.scale_y; b->y *= entry.scale_y; c->y *= entry.scale_y; d->y *= entry.scale_y;
    if (item->scale == 1 || item->scale == 5) {
        a->x *= magnification; b->x *= magnification; c->x *= magnification; d->x *= magnification;
        a->y *= magnification; b->y *= magnification; c->y *= magnification; d->y *= magnification;
    } else if (item->scale == 2 || item->scale == 6) {
        a->x *= magnification * .5f; b->x *= magnification * .5f;
        c->x *= magnification * .5f; d->x *= magnification * .5f;
        a->y *= magnification * .5f; b->y *= magnification * .5f;
        c->y *= magnification * .5f; d->y *= magnification * .5f;
    }
    float x = item->secondary.x * item->stretch.x;
    float y = item->secondary.y * item->stretch.y;
    if (item->related && !(item->flags & 0x100)) {
        x *= item->related->secondary.x * item->related->stretch.x;
        y *= item->related->secondary.y * item->related->stretch.y;
    }
    a->x *= x; b->x *= x; c->x *= x; d->x *= x;
    a->y *= y; b->y *= y; c->y *= y; d->y *= y;
    Vec point;
    item->world_position(&point);
    a->x += point.x; a->y += point.y; a->z += point.z;
    b->x += point.x; b->y += point.y; b->z += point.z;
    c->x += point.x; c->y += point.y; c->z += point.z;
    d->x += point.x; d->y += point.y; d->z += point.z;
    a->z = b->z = c->z = d->z = item->world.z + item->pos.z + item->offset.z;
}

void Manager::support_4c8780(Object *item, Vec *a, Vec *b, Vec *c, Vec *d) {
    const auto &material = animation->resources[item->file]->entries[item->index];
    float angle = item->support_404ae0()->z + material.rotation;
    angle=wrap(angle);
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
        horizontal[i] = x[i] - item->auxiliary.x;
        vertical[i] = y[i] - item->auxiliary.y;
    }
    for (int i = 0; i < 4; ++i) {
        horizontal[i] = (material.offset_x + horizontal[i]) * material.scale_x;
        vertical[i] = (material.offset_y + vertical[i]) * material.scale_y;
    }
    if (item->scale == 1 || item->scale == 5) {
        for (int i = 0; i < 4; ++i) {
            horizontal[i] *= magnification;
            vertical[i] *= magnification;
        }
    } else if (item->scale == 2 || item->scale == 6) {
        for (int i = 0; i < 4; ++i) {
            horizontal[i] *= magnification * .5f;
            vertical[i] *= magnification * .5f;
        }
    }
    Vec point;
    item->world_position(&point);
    float sx = item->secondary.x * item->stretch.x;
    float sy = item->secondary.y * item->stretch.y;
    if (item->related && !(item->flags & 0x100)) {
        sx *= item->related->secondary.x * item->related->stretch.x;
        sy *= item->related->secondary.y * item->related->stretch.y;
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

void Object::support_4ca2e0(Vec *out) {
    switch (style) {
    case 0:
        animation->support_4c8d30(this, out, out+1, out+2, out+3);
        return;
    case 1:
        animation->support_4c8780(this, out, out+1, out+2, out+3);
        return;
    case 2:
    case 3:
        animation->support_4c8d30(this, out, out+1, out+2, out+3);
        break;
    }
}
