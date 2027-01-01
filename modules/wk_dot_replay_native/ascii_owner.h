#pragma once
#include <cstring>

struct AsciiMessage {
    char text[256];
    Vec position;
    unsigned color;
    float first, second, mask;
    unsigned reserved, scale, type, style;
    int layer, lifetime;
    unsigned p1, p2;
    AsciiMessage() noexcept {
        std::memset(text,0,sizeof(text));
        position.x=0; position.y=0; position.z=0;
        color=0; first=0; second=0; mask=0; reserved=0;
        scale=0; type=0; style=0; layer=0; lifetime=0; p1=0; p2=0;
    }
};
static_assert(sizeof(AsciiMessage)==0x13c);
class AsciiInf : public TaskInf {
public:
    Object first_sprite, second_sprite;
    AsciiMessage messages[320];
    int count;
    unsigned color, shadow;
    float first, second;
    unsigned scale, unknown, style, type;
    int layer, lifetime;
    unsigned p1, p2, mask, field, epoch;
    Bank *font;
    unsigned font_state[2];
    FrameTask *text_update,*text_draw,*overlay_update,*overlay_draw;
    AsciiInf() noexcept {
        font_state[0]=0; font_state[1]=0;
        count=0; scale=0; style=0; type=0;
        layer=0; lifetime=0; p1=1; p2=1; mask=0;
        field=9; epoch=0; font=nullptr;
        text_update=nullptr; text_draw=nullptr; overlay_update=nullptr; overlay_draw=nullptr;
    }
    __declspec(dllexport) void drawGlyph(AsciiMessage*);
    __declspec(dllexport) int drawLayer(int);
    __declspec(dllexport) inline int overlay();
    __declspec(dllexport) int initializeFonts();
    ~AsciiInf() noexcept override;
    __declspec(dllexport) void expireMessages();
    __declspec(dllexport) inline int nextEpoch();
    __declspec(dllexport) void activate() override;
};
static_assert(sizeof(AsciiInf)==0x197d4 &&
              __builtin_offsetof(AsciiInf,first_sprite)==0x10 &&
              __builtin_offsetof(AsciiInf,second_sprite)==0x644 &&
              __builtin_offsetof(AsciiInf,messages)==0xc78 &&
              __builtin_offsetof(AsciiInf,count)==0x19778 &&
              __builtin_offsetof(AsciiInf,text_update)==0x197c4 &&
              __builtin_offsetof(AsciiInf,overlay_draw)==0x197d0);
extern "C" AsciiInf *ascii_manager;
