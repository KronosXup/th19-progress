static __forceinline float *get_scale() { return &text_scale; }
void Graphics::support_401ae0(int n) {
    selected = &views[n];
    project_view(selected, &selected->active);
    support_535a50(selected);
    device->SetViewport(&selected->main);
    animation->offset_x = float(selected->field_x);
    animation->offset_y = float(selected->field_y);
    animation->shake_x = selected->offset[2].x;
    animation->shake_y = selected->offset[2].y;
    selection = 0;
}
__declspec(noinline) void support_4e5640(MessagePoint *point, int index, const Choice *items, int tick,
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
    support_4e5640(position, n, s, time, displace);
}
void Notifications::support_4e5750() {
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
void Notifications::support_4e6c30(const MessagePoint *point, const char *text) {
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
int Notifications::support_4e6b60(int which) {
    int left = count > 320 ? 320 : count;
    auto *p = messages;
    for (; left > 0; --left, ++p)
        if (p->layer == which)
            submit(p);
    animation->flush();
    graphics.support_401ae0(2);
    return 1;
}
__forceinline int Notifications::overlay() {
    graphics.support_401ae0(0);
    animation->support_4ca360();
    mode = 2;
    support_4e6b60(1);
    mode = 0;
    animation->support_4ca360();
    graphics.support_401ae0(2);
    return 1;
}
int Notifications::support_4e5800() { return overlay(); }
__declspec(dllexport) int __cdecl support_4e6d60(Notifications *n) {
    graphics.support_401ae0(2);
    return n->support_4e6b60(4);
}
__declspec(dllexport) int __cdecl support_4e6d80(Notifications *n) {
    graphics.support_401ae0(2);
    return n->support_4e6b60(3);
}
__declspec(dllexport) int __cdecl support_4e6da0(Notifications *n) {
    graphics.selected = &graphics.views[2];
    project_view(graphics.selected, &graphics.selected->alt);
    support_535a50(graphics.selected);
    graphics.device->SetViewport(&graphics.selected->alt);
    animation->offset_x = float(graphics.selected->field_x) + (296.f / 2.f + 16.f - 320.f);
    animation->offset_y = float(graphics.selected->field_y);
    animation->shake_x = graphics.selected->offset[0].x;
    animation->shake_y = graphics.selected->offset[0].y;
    graphics.selection = 0;
    int value = n->support_4e6b60(2);
    graphics.support_401ae0(2);
    return value;
}
__declspec(dllexport) int __cdecl support_4e6e90(Notifications *n) { return n->overlay(); }
__declspec(dllexport) int __cdecl support_4e6ef0(Notifications *n) { return n->support_4e6b60(0); }
__declspec(dllexport) int __cdecl support_4e6f00(Notifications *n) {
    n->support_4e5750();
    ++n->epoch;
    return 1;
}
