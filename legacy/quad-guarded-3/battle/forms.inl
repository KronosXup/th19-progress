__forceinline u32 Region::f_51ec60(const Vec* start, float w, float h, float rotation, int frames,
                                   int damage) {
    begin(start, 0);
    this->w = w;
    this->h = h;
    heading.value = wrap(rotation);
    spin = 0;
    TimeState* t = &lifetime;
    if (!(t->flags & 1)) {
        t->current = 0;
        t->fraction = 0;
        t->slot = 0;
        t->flags |= 1;
    }
    t->current = frames;
    t->fraction = float(frames);
    t->previous = frames - 1;
    power = damage;
    extra = 0;
    limit = 9999999;
    interval = 1;
    special = 0;
    frameDamage = 0;
    cooldown = 0;
    total = 0;
    return id;
}

RegionId* CircleList::f_51f320(RegionId* output, const Vec* start, float w, float h,
                               float rotation, int frames, int damage) {
    output->value = serial;
    auto* r = f_51eac0();
    if (r) {
        int which = index;
        r->index = which;
        r->side = &sides[which];
        output->value = r->f_51ec60(start, w, h, rotation, frames, damage);
    } else {
        output->value = 0;
    }
    return output;
}
__forceinline u32 Region::f_51edd0(const Vec* start, float w, float h, float rotation, int frames,
                                   int damage) {
    begin(start, 4);
    this->w = w;
    this->h = h;
    heading.value = wrap(rotation);
    spin = 0;
    TimeState* t = &lifetime;
    if (!(t->flags & 1)) {
        t->current = 0;
        t->fraction = 0;
        t->slot = 0;
        t->flags |= 1;
    }
    t->current = 1;
    t->fraction = float(1);
    t->previous = 1 - 1;
    power = 10;
    extra = 0;
    limit = 9999999;
    interval = 1;
    special = 0;
    frameDamage = 0;
    cooldown = 0;
    total = 0;
    return id;
}

RegionId* CircleList::f_51f4e0(RegionId* output, const Vec* start, float w, float h,
                               float rotation, int frames, int damage) {
    output->value = serial;
    auto* r = f_51eac0();
    if (r) {
        int which = index;
        r->index = which;
        r->side = &sides[which];
        output->value = r->f_51edd0(start, w, h, rotation, frames, damage);
    } else {
        output->value = 0;
    }
    return output;
}
__forceinline u32 Region::f_51ef40(const Vec* start, float outer, float inner, float rotation,
                                   int count, int frames, int damage) {
    begin(start, 8);
    radius = outer;
    this->inner = inner;
    heading.value = wrap(rotation);
    TimeState* t = &lifetime;
    if (!(t->flags & 1)) {
        t->current = 0;
        t->fraction = 0;
        t->slot = 0;
        t->flags |= 1;
    }
    t->current = 1;
    t->fraction = float(1);
    t->previous = 1 - 1;
    power = 10;
    extra = 0;
    limit = 9999999;
    interval = 1;
    special = 0;
    frameDamage = 0;
    cooldown = 0;
    total = 0;
    segments = 5;
    return id;
}

RegionId* CircleList::f_51f6a0(RegionId* output, const Vec* start, float outer, float inner,
                               float rotation, int count, int frames, int damage) {
    output->value = serial;
    auto* r = f_51eac0();
    if (r) {
        int which = index;
        r->index = which;
        r->side = &sides[which];
        output->value = r->f_51ef40(start, outer, inner, rotation, count, frames, damage);
    } else {
        output->value = 0;
    }
    return output;
}
__forceinline u32 Region::f_51f0b0(const Vec* start, float extent, float rotation, int count,
                                   int frames, int damage) {
    begin(start, 6);
    radius = extent;
    growth = 0;
    heading.value = wrap(rotation);
    TimeState* t = &lifetime;
    if (!(t->flags & 1)) {
        t->current = 0;
        t->fraction = 0;
        t->slot = 0;
        t->flags |= 1;
    }
    t->current = 1;
    t->fraction = float(1);
    t->previous = 1 - 1;
    power = damage;
    extra = 0;
    limit = 9999999;
    interval = 1;
    special = 0;
    frameDamage = 0;
    cooldown = 0;
    total = 0;
    segments = count;
    return id;
}

RegionId* CircleList::f_51f860(RegionId* output, const Vec* start, float extent, float rotation,
                               int count, int frames, int damage) {
    output->value = serial;
    auto* r = f_51eac0();
    if (r) {
        int which = index;
        r->index = which;
        r->side = &sides[which];
        output->value = r->f_51f0b0(start, extent, rotation, count, frames, damage);
    } else {
        output->value = 0;
    }
    return output;
}
__forceinline u32 Region::f_51f220(const Vec* start, float extent, float step, int frames,
                                   int damage) {
    begin(start, 2);
    radius = extent;
    growth = step;
    TimeState* t = &lifetime;
    if (!(t->flags & 1)) {
        t->current = 0;
        t->fraction = 0;
        t->slot = 0;
        t->flags |= 1;
    }
    t->current = frames;
    t->fraction = float(frames);
    t->previous = frames - 1;
    power = damage;
    extra = 0;
    limit = 9999999;
    interval = 1;
    special = 0;
    frameDamage = 0;
    cooldown = 0;
    total = 0;
    return id;
}

RegionId* CircleList::f_5200f0(RegionId* output, const Vec* start, float extent, float step,
                               int frames, int damage) {
    output->value = serial;
    auto* r = f_51eac0();
    if (r) {
        int which = index;
        r->index = which;
        r->side = &sides[which];
        output->value = r->f_51f220(start, extent, step, frames, damage);
    } else {
        output->value = 0;
    }
    return output;
}