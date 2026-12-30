#include <new>
// View and projection matrices are initialized by a later step.
struct Viewport {
    struct Direction {
        float x, y, z;
        __forceinline Direction() : x(0), y(0), z(0) {}
    };
    struct Rect {
        unsigned x, y, width, height;
        float front, back;
    };
    struct Quad {
        float a, b, c, d;
    };
    struct Offset {
        float x, y;
        __forceinline Offset() : x(0), y(0) {}
    };
    Direction eye, look, up, offset, forward, right, axis, origin;
    Matrix view, projection;
    Rect active;
    Direction shift;
    Rect main, secondary, third;
    Offset offsets[3];
    Offset bias;
    Direction direction;
    Quad clip;
    int option;
    __forceinline Viewport() : active{}, main{}, secondary{}, third{}, clip{}, option(0) {}
    __declspec(dllexport) __declspec(noinline) Viewport *f_40c480() { return ::new (this) Viewport; }
};
static_assert(sizeof(Viewport) == 0x18c);
