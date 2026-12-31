#include <array>
extern "C" void *__cdecl memcpy(void *, const void *, unsigned);
static inline void transform(ColorPoint::Point &p, float u, float v, float x, float y, float sn,
                                    float cs) {
    p.x = u * cs - v * sn + x;
    p.y = u * sn + v * cs + y;
}
extern "C" {
double __cdecl runtime_sin(double);
double __cdecl runtime_cos(double);
}
int Anm::support_4c42b0(float x, float y, float width, float height, float rotation, u32 left, u32 right,
                  int across, int down) {
    auto dim = [](u32 color) { return (color & 0xffffff) | ((color >> 1) & 0x7f000000); };
    support_4c4d20(x, y, width + 1.f, height + 1.f, rotation, dim(left), dim(right), across, down);
    support_4c4d20(x, y, width, height, rotation, left, right, across, down);
    return 0;
}
int Anm::support_4c4380(float x, float y, float width, float height, float rotation, u32 left, u32 right,
                  int across, int down) {
    int size = 3;
    auto *v = color_current;
    if (reinterpret_cast<unsigned>(v) + size * sizeof(ColorPoint) <
        reinterpret_cast<unsigned>(color_data + 65536)) {
        support_4ca360();
        float sn = float(runtime_sin(rotation));
        float cs = float(runtime_cos(rotation));
        std::array<float, 3> u{}, v0{};
        switch (across) {
        case 0:
            u[0] = u[2] = -width / 3.f;
            u[1] = width * 2.f / 3.f;
            break;
        case 1:
            u[1] = width;
            break;
        case 2:
            u[0] = u[2] = -width;
            break;
        }
        switch (down) {
        case 0:
            v0[0] = -height * .5f;
            v0[2] = height * .5f;
            v0[1] = 0.f;
            break;
        case 1:
            v0[2] = height;
            v0[1] = height / 2.f;
            break;
        case 2:
            v0[0] = -height;
            v0[1] = -height / 2.f;
            break;
        }
        v[0].z = v[1].z = v[2].z = 0.f;
        v[0].point = {u[0] * cs - v0[0] * sn + x, u[0] * sn + v0[0] * cs + y};
        v[1].point = {u[1] * cs - v0[1] * sn + x, u[1] * sn + v0[1] * cs + y};
        v[2].point = {u[2] * cs - v0[2] * sn + x, u[2] * sn + v0[2] * cs + y};
        auto &out0 = v[0].point;
        out0.x += offset_x;
        out0.y += offset_y;
        auto &out1 = v[1].point;
        out1.x += offset_x;
        out1.y += offset_y;
        auto &out2 = v[2].point;
        out2.x += offset_x;
        out2.y += offset_y;
        v[0].rhw = v[1].rhw = v[2].rhw = 1.f;
        v[0].color = v[2].color = left;
        v[1].color = right;
        if (graphics.field14) {
            animation->support_4ca360();
            graphics.field14 = 0;
            graphics.device->SetRenderState(14, 0);
        }
        if (stage2 != 1)
            stage2 = 1;
        apply_stage(2);
        graphics.device->SetFVF(0x44);
        graphics.device->DrawPrimitiveUP(5, 1, color_current, sizeof(ColorPoint));
        color_current += size;
        ++submitted;
    }
    return 0;
}
int Anm::support_4c46b0(float x, float y, float width, float rotation, u32 left, u32 right, int across,
                  int down) {
    int size = 2;
    auto *v = color_current;
    if (reinterpret_cast<unsigned>(v) + size * sizeof(ColorPoint) <
        reinterpret_cast<unsigned>(color_data + 65536)) {
        support_4ca360();
        float sn = float(runtime_sin(rotation));
        float cs = float(runtime_cos(rotation));
        float horizontal[2] = {};
        switch (across) {
        case 0:
            horizontal[0] = -width * .5f;
            horizontal[1] = width * .5f;
            break;
        case 1:
            horizontal[0] = 0.f;
            horizontal[1] = width;
            break;
        case 2:
            horizontal[0] = -width;
            horizontal[1] = 0.f;
            break;
        }
        v[0].z = v[1].z = 0.f;
        auto &dest0 = v[0].point;
        dest0.x = horizontal[0] * cs - 0.f * sn + x;
        dest0.y = horizontal[0] * sn + 0.f * cs + y;
        auto &dest1 = v[1].point;
        dest1.x = horizontal[1] * cs - 0.f * sn + x;
        dest1.y = horizontal[1] * sn + 0.f * cs + y;
        {
            auto &point = v[0];
            point.point.x += offset_x;
            point.point.y += offset_y;
        }
        {
            auto &point = v[1];
            point.point.x += offset_x;
            point.point.y += offset_y;
        }
        v[0].rhw = v[1].rhw = v[2].rhw = v[3].rhw = v[4].rhw = 1.f;
        v[0].color = left;
        v[1].color = right;
        if (graphics.field14) {
            animation->support_4ca360();
            graphics.field14 = 0;
            graphics.device->SetRenderState(14, 0);
        }
        if (stage2 != 1)
            stage2 = 1;
        apply_stage(2);
        graphics.device->SetFVF(0x44);
        graphics.device->DrawPrimitiveUP(3, 1, color_current, sizeof(ColorPoint));
        color_current += size;
        ++submitted;
    }
    return 0;
}
int Anm::support_4c4910(float x, float y, float width, float height, float rotation, u32 left, u32 right,
                  int across, int down) {
    int size = 5;
    auto *v = color_current;
    if (reinterpret_cast<unsigned>(v) + size * sizeof(ColorPoint) <
        reinterpret_cast<unsigned>(color_data + 65536)) {
        support_4ca360();
        float sn = float(runtime_sin(rotation));
        float cs = float(runtime_cos(rotation));
        float u[4]{}, v0[4]{};
        switch (across) {
        case 0:
            u[0] = u[3] = -width * .5f;
            u[1] = u[2] = width * .5f;
            break;
        case 1:
            u[0] = u[3] = 0.f;
            u[1] = u[2] = width;
            break;
        case 2:
            u[0] = u[3] = -width;
            u[1] = u[2] = 0.f;
            break;
        }
        switch (down) {
        case 0:
            v0[0] = v0[1] = -height * .5f;
            v0[2] = v0[3] = height * .5f;
            break;
        case 1:
            v0[0] = v0[1] = 0.f;
            v0[2] = v0[3] = height;
            break;
        case 2:
            v0[0] = v0[1] = -height;
            v0[2] = v0[3] = 0.f;
            break;
        }
        auto &row0 = v[0].point;
        row0.x = u[0] * cs - v0[0] * sn + x;
        row0.y = u[0] * sn + v0[0] * cs + y;
        auto &row1 = v[1].point;
        row1.x = u[1] * cs - v0[1] * sn + x;
        row1.y = u[1] * sn + v0[1] * cs + y;
        auto &row3 = v[3].point;
        row3.x = u[3] * cs - v0[3] * sn + x;
        row3.y = u[3] * sn + v0[3] * cs + y;
        auto &row2 = v[2].point;
        row2.x = u[2] * cs - v0[2] * sn + x;
        row2.y = u[2] * sn + v0[2] * cs + y;
        memcpy(&v[4].point, &v[0].point, sizeof(v[0].point));
        v[0].z = v[1].z = v[2].z = v[3].z = v[4].z = 0.f;
        auto &out0 = v[0].point;
        out0.x += offset_x;
        out0.y += offset_y;
        auto &out1 = v[1].point;
        out1.x += offset_x;
        out1.y += offset_y;
        auto &out2 = v[2].point;
        out2.x += offset_x;
        out2.y += offset_y;
        auto &out3 = v[3].point;
        out3.x += offset_x;
        out3.y += offset_y;
        auto &out4 = v[4].point;
        out4.x += offset_x;
        out4.y += offset_y;
        v[0].rhw = v[1].rhw = v[2].rhw = v[3].rhw = v[4].rhw = 1.f;
        v[0].color = v[3].color = v[4].color = left;
        v[1].color = v[2].color = right;
        if (graphics.field14) {
            animation->support_4ca360();
            graphics.field14 = 0;
            graphics.device->SetRenderState(14, 0);
        }
        if (stage2 != 1)
            stage2 = 1;
        apply_stage(2);
        graphics.device->SetFVF(0x44);
        graphics.device->DrawPrimitiveUP(3, 4, color_current, sizeof(ColorPoint));
        color_current += size;
        ++submitted;
    }
    return 0;
}
int Anm::support_4c4d20(float x, float y, float width, float height, float rotation, u32 left, u32 right,
                  int across, int down) {
    int size = 4;
    auto *v = color_current;
    if (reinterpret_cast<unsigned>(v) + size * sizeof(ColorPoint) <
        reinterpret_cast<unsigned>(color_data + 65536)) {
        support_4ca360();
        float sn = float(runtime_sin(rotation));
        float cs = float(runtime_cos(rotation));
        float u[4]{}, v0[4]{};
        switch (across) {
        case 0:
            u[0] = u[2] = -width * .5f;
            u[1] = u[3] = width * .5f;
            break;
        case 1:
            u[0] = u[2] = 0.f;
            u[1] = u[3] = width;
            break;
        case 2:
            u[0] = u[2] = -width;
            u[1] = u[3] = 0.f;
            break;
        }
        switch (down) {
        case 0:
            v0[0] = v0[1] = -height * .5f;
            v0[2] = v0[3] = height * .5f;
            break;
        case 1:
            v0[0] = v0[1] = 0.f;
            v0[2] = v0[3] = height;
            break;
        case 2:
            v0[0] = v0[1] = -height;
            v0[2] = v0[3] = 0.f;
            break;
        }
        v[0].z = v[1].z = v[2].z = v[3].z = 0.f;
        auto &row0 = v[0].point;
        row0.x = u[0] * cs - v0[0] * sn + x;
        row0.y = u[0] * sn + v0[0] * cs + y;
        auto &row1 = v[1].point;
        row1.x = u[1] * cs - v0[1] * sn + x;
        row1.y = u[1] * sn + v0[1] * cs + y;
        auto &row2 = v[2].point;
        row2.x = u[2] * cs - v0[2] * sn + x;
        row2.y = u[2] * sn + v0[2] * cs + y;
        auto &row3 = v[3].point;
        row3.x = u[3] * cs - v0[3] * sn + x;
        row3.y = u[3] * sn + v0[3] * cs + y;
        {
            auto &ref = v[0];
            auto &px = ref.point.x;
            auto &py = ref.point.y;
            px += offset_x;
            py += offset_y;
        }
        {
            auto &ref = v[1];
            auto &px = ref.point.x;
            auto &py = ref.point.y;
            px += offset_x;
            py += offset_y;
        }
        {
            auto &ref = v[2];
            auto &px = ref.point.x;
            auto &py = ref.point.y;
            px += offset_x;
            py += offset_y;
        }
        {
            auto &ref = v[3];
            auto &px = ref.point.x;
            auto &py = ref.point.y;
            px += offset_x;
            py += offset_y;
        }
        v[0].rhw = v[1].rhw = v[2].rhw = v[3].rhw = 1.f;
        v[0].color = v[2].color = left;
        v[1].color = v[3].color = right;
        if (graphics.field14) {
            animation->support_4ca360();
            graphics.field14 = 0;
            graphics.device->SetRenderState(14, 0);
        }
        if (stage2 != 1)
            stage2 = 1;
        apply_stage(2);
        graphics.device->SetFVF(0x44);
        graphics.device->DrawPrimitiveUP(5, 2, color_current, sizeof(ColorPoint));
        color_current += size;
        ++submitted;
    }
    return 0;
}
struct ColorRequest {
    float x, y, width, height, angle;
    u32 left, right;
    int across, down;
};
extern "C" __declspec(dllexport) int paint_triangle(Anm *owner, const ColorRequest &q) {
    return owner->support_4c4380(q.x, q.y, q.width, q.height, q.angle, q.left, q.right, q.across, q.down);
}
extern "C" __declspec(dllexport) int paint_line(Anm *owner, const ColorRequest &q) {
    return owner->support_4c46b0(q.x, q.y, q.width, q.angle, q.left, q.right, q.across, q.down);
}
extern "C" __declspec(dllexport) int trace_box(Anm *owner, const ColorRequest &q) {
    return owner->support_4c4910(q.x, q.y, q.width, q.height, q.angle, q.left, q.right, q.across, q.down);
}
extern "C" __declspec(dllexport) int paint_box(Anm *owner, const ColorRequest &q) {
    return owner->support_4c4d20(q.x, q.y, q.width, q.height, q.angle, q.left, q.right, q.across, q.down);
}
extern "C" __declspec(dllexport) int dispatch_color(Anm *owner, int mode, const ColorRequest &q) {
    switch (mode) {
    case 0:
        return owner->support_4c42b0(q.x, q.y, q.width, q.height, q.angle, q.left, q.right, q.across, q.down);
    case 1:
        return owner->support_4c4380(q.x, q.y, q.width, q.height, q.angle, q.left, q.right, q.across, q.down);
    case 2:
        return owner->support_4c46b0(q.x, q.y, q.width, q.angle, q.left, q.right, q.across, q.down);
    case 3:
        return owner->support_4c4910(q.x, q.y, q.width, q.height, q.angle, q.left, q.right, q.across, q.down);
    case 4:
        return owner->support_4c4d20(q.x, q.y, q.width, q.height, q.angle, q.left, q.right, q.across, q.down);
    default:
        return -1;
    }
}