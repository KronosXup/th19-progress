void Manager::f_4c8d30(Object *item, Vec *a, Vec *b, Vec *c, Vec *d) {
    auto coordinate=[](const float *row,int corner)->float{return row[corner];};
    const float *sx = anchor_x[item->g[1]];
    a->x = coordinate(sx,0); b->x = coordinate(sx,1); c->x = coordinate(sx,2); d->x = coordinate(sx,3);
    const float *sy = anchor_y[item->g[2]];
    a->y = coordinate(sy,0); b->y = coordinate(sy,1); c->y = coordinate(sy,2); d->y = coordinate(sy,3);
    a->x *= item->width; b->x *= item->width; c->x *= item->width; d->x *= item->width;
    a->y *= item->height; b->y *= item->height; c->y *= item->height; d->y *= item->height;
    a->x -= item->glyph_pivot.x; b->x -= item->glyph_pivot.x; c->x -= item->glyph_pivot.x; d->x -= item->glyph_pivot.x;
    a->y -= item->glyph_pivot.y; b->y -= item->glyph_pivot.y; c->y -= item->glyph_pivot.y; d->y -= item->glyph_pivot.y;
    Entry &entry = animation->resources[item->other_file]->entries[item->index];
    a->x += entry.x; b->x += entry.x; c->x += entry.x; d->x += entry.x;
    a->y += entry.y; b->y += entry.y; c->y += entry.y; d->y += entry.y;
    a->x *= entry.sx; b->x *= entry.sx; c->x *= entry.sx; d->x *= entry.sx;
    a->y *= entry.sy; b->y *= entry.sy; c->y *= entry.sy; d->y *= entry.sy;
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
    const Pair xy=item->worldXY();
    Vec point(xy,item->world.z+item->pos.z+item->offset.z);
    item->screen(&point);
    *a += point;
    *b += point;
    *c += point;
    *d += point;
    a->z = b->z = c->z = d->z = item->world.z + item->pos.z + item->offset.z;
}

void Manager::f_4c8780(Object *item, Vec *a, Vec *b, Vec *c, Vec *d) {
    const auto &material = animation->resources[item->other_file]->entries[item->index];
    float angle = item->support_404ae0()->z + material.rotation;
    angle=Math::wrap(angle);
    const float sn = float(runtime_sin(angle));
    const float cs = float(runtime_cos(angle));
    const auto &row_x = anchor_x[item->g[1]];
    float horizontal[4] = {row_x[0], row_x[1], row_x[2], row_x[3]};
    const auto &row_y = anchor_y[item->g[2]];
    float vertical[4] = {row_y[0], row_y[1], row_y[2], row_y[3]};
    float x[4], y[4];
    for (int i = 0; i < 4; ++i) {
        x[i] = horizontal[i] * item->width;
        y[i] = vertical[i] * item->height;
        horizontal[i] = x[i] - item->glyph_pivot.x;
        vertical[i] = y[i] - item->glyph_pivot.y;
    }
    for (int i = 0; i < 4; ++i) {
        horizontal[i] = (material.x + horizontal[i]) * material.sx;
        vertical[i] = (material.y + vertical[i]) * material.sy;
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
    item->support_404230(&point);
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


void Object::prepareCorners(Vec *out) {
    switch(style) {
    case 0:
        animation->f_4c8d30(this,out,out+1,out+2,out+3);
        return;
    case 1:
        animation->f_4c8780(this,out,out+1,out+2,out+3);
        return;
    case 2: case 3:
        animation->f_4c8d30(this,out,out+1,out+2,out+3);
        break;
    }
}
