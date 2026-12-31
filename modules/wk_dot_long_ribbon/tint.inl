using Point2 = ColorPoint::Point;
int Anm::support_4c3080(float x, float y, u32 color) {
    auto *p = color_current;
    if (p < color_data + 65536) {
        support_4ca360();
        p->point.x = x + offset_x;
        p->point.y = y + offset_y;
        p->z = 0.f;
        p->rhw = 1.f;
        p->color = color;
        if (graphics.field14) {
            animation->support_4ca360();
            graphics.field14 = 0;
            graphics.device->SetRenderState(14, 0);
        }
        if (stage2 != 1)
            stage2 = 1;
        apply_stage(2);
        graphics.device->SetFVF(0x44);
        graphics.device->DrawPrimitiveUP(1, 1, color_current, sizeof(ColorPoint));
        ++color_current;
        ++submitted;
    }
    return 0;
}
extern "C" __declspec(dllexport) int draw_point(Anm *owner, const ColorRequest &item) {
    return owner->support_4c3080(item.x, item.y, item.left);
}
__declspec(dllexport) int __stdcall support_4c3f40(int count, const Vec *base, const Point2 *positions,
                                             const u32 *colors) {
    auto &owner = *animation;
    ColorPoint *v = owner.color_current;
    if (reinterpret_cast<unsigned>(v) + (count + 1) * sizeof(*v) <
        reinterpret_cast<unsigned>(owner.color_data + 65536)) {
        owner.support_4ca360();
        for (int i = 0; i < count; ++i, ++positions, ++v, ++colors) {
            auto &p = *v;
            auto &q = p.point;
            q.x = (*base).x + (*positions).x;
            q.y = (*positions).y + (*base).y;
            p.z = 0;
            p.rhw = 1.f;
            p.color = *colors;
            q.x += owner.offset_x;
            q.y += owner.offset_y;
        }
        if (owner.stage2 != 1)
            owner.stage2 = 1;
        owner.apply_stage(2);
        graphics.device->SetFVF(0x44);
        graphics.device->DrawPrimitiveUP(3, count - 1, owner.color_current, 20);
        owner.color_current += count;
        ++owner.submitted;
    }
    return 0;
}
