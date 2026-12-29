static __forceinline float *get_scale() { return &text_scale; }
void Graphics::f_401ae0(int n) {
    selected = &views[n];
    project_view(selected, &selected->active);
    f_535a50(selected);
    device->SetViewport(&selected->main);
    animation->offset_x = float(selected->field_x);
    animation->offset_y = float(selected->field_y);
    animation->width = selected->dims.sub_width;
    animation->height = selected->dims.sub_height;
    selection = 0;
}
__declspec(noinline) void f_4e5640(MessagePoint *point, int index, const Choice *items, int tick,
                                   int offset) {
    for (int j = 0; j < items->length; ++j)
        if (items->rows[j] == index) {
            notifications->color = 0xff808080;
            notifications->shadow = 0x40ffffff;
            return;
        }
    if (items->current == index) {
        if (!tick) {
            notifications->shadow = 0xff000000;
            notifications->color = 0xffffff80;
        } else if (tick % 4 < 2) {
            notifications->color = 0xff000000;
            notifications->shadow = 0xffffff80;
        } else {
            notifications->shadow = 0xffffffff;
            notifications->color = 0xffffff80;
        }
        if (offset > 0) {
            float delta = displacement[offset].x;
            point->x = delta / 2.f + point->x;
            point->y = delta / 2.f + point->y;
        }
    } else {
        notifications->color = 0xff808060;
        notifications->shadow = 0xff404040;
        return;
    }
}
extern "C" __declspec(dllexport) void select_line(MessagePoint *position, int n, const Choice *s, int time,
                                                  int displace) {
    f_4e5640(position, n, s, time, displace);
}
void Notifications::f_4e5750() {
    int live = 0;
    int end = count > 320 ? 320 : count;
    for (int j = 0; j < end; ++j) {
        if (--messages[j].lifetime < 0)
            continue;
        if (live != j)
            messages[live] = messages[j];
        ++live;
    }
    count = live;
}
void Notifications::f_4e6c30(const MessagePoint *point, const char *text) {
    if (count >= 320)
        return;
    auto &message = messages[count++];
    text_copy(message.text, 256, text);
    message.position = *point;
    const float factor = *get_scale();
    message.position.x = factor * message.position.x;
    message.position.y = factor * message.position.y;
    message.position.z = factor * message.position.z;
    message.layer = layer;
    message.color = color;
    message.first = first;
    message.second = second;
    message.scale = scale;
    message.type = type;
    message.style = style;
    message.lifetime = lifetime;
    message.p1 = p1;
    message.p2 = p2;
    message.mask = mask;
}
int Notifications::f_4e6b60(int which) {
    int left = count > 320 ? 320 : count;
    auto *p = messages;
    for (; left > 0; --left, ++p)
        if (p->layer == which)
            submit(p);
    animation->flush();
    graphics.f_401ae0(2);
    return 1;
}
__forceinline int Notifications::overlay() {
    graphics.f_401ae0(0);
    animation->f_4ca360();
    mode = 2;
    f_4e6b60(1);
    mode = 0;
    animation->f_4ca360();
    graphics.f_401ae0(2);
    return 1;
}
int Notifications::f_4e5800() { return overlay(); }
__declspec(dllexport) int __cdecl f_4e6d60(Notifications *n) {
    graphics.f_401ae0(2);
    return n->f_4e6b60(4);
}
__declspec(dllexport) int __cdecl f_4e6d80(Notifications *n) {
    graphics.f_401ae0(2);
    return n->f_4e6b60(3);
}
__declspec(dllexport) int __cdecl f_4e6da0(Notifications *n) {
    graphics.selected = &graphics.views[2];
    project_view(graphics.selected, &graphics.selected->alt);
    f_535a50(graphics.selected);
    graphics.device->SetViewport(&graphics.selected->alt);
    animation->offset_x = float(graphics.selected->field_x) + (296.f / 2.f + 16.f - 320.f);
    animation->offset_y = float(graphics.selected->field_y);
    animation->width = graphics.selected->dims.width;
    animation->height = graphics.selected->dims.height;
    graphics.selection = 0;
    int value = n->f_4e6b60(2);
    graphics.f_401ae0(2);
    return value;
}
__declspec(dllexport) int __cdecl f_4e6e90(Notifications *n) { return n->overlay(); }
__declspec(dllexport) int __cdecl f_4e6ef0(Notifications *n) { return n->f_4e6b60(0); }
__declspec(dllexport) int __cdecl f_4e6f00(Notifications *n) {
    n->f_4e5750();
    ++n->epoch;
    return 1;
}
