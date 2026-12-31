struct ViewRect {
    unsigned x, y, width, height;
    float near_z, far_z;
};
struct Matrix {
    float element[16];
};
struct Shift {
    float x, y;
};
struct Transforms {
    u8 a[0x60];
    Matrix world, view;
    ViewRect active;
    int field_z, field_x, field_y;
    ViewRect main, alt, third;
    union {
        struct {
            int width, height, extra[2], sub_width, sub_height;
        } dims;
        Shift offset[3];
    };
    u8 tail[0x18c - 0x164];
};
struct Graphics {
    u8 prefix[8];
    Device *device;
    u8 a[0xec - 12];
    unsigned format;
    u8 b[0x2d4 - 0xf0];
    Transforms views[4];
    Transforms *selected;
    unsigned selection;
    u8 c[0xbcc - 0x90c];
    int field28, field14;
};
extern "C" {extern Graphics graphics;extern int effect_stop;extern float text_scale;}
static_assert(__builtin_offsetof(Transforms, offset)==0x14c && sizeof(Transforms)==0x18c);
static_assert(__builtin_offsetof(Graphics,views)==0x2d4 && __builtin_offsetof(Graphics,selected)==0x904);
