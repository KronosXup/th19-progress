struct SurfaceDesc { unsigned format, type, usage, pool, multisample, quality, width, height; };
struct MappedPixels { int pitch; void *bits; };
struct TextureLevel {
    virtual void __stdcall slot0() = 0;
    virtual void __stdcall slot1() = 0;
    virtual unsigned __stdcall Release() = 0;
    virtual void __stdcall slot3() = 0;
    virtual void __stdcall slot4() = 0;
    virtual void __stdcall slot5() = 0;
    virtual void __stdcall slot6() = 0;
    virtual void __stdcall slot7() = 0;
    virtual void __stdcall slot8() = 0;
    virtual void __stdcall slot9() = 0;
    virtual void __stdcall slot10() = 0;
    virtual void __stdcall slot11() = 0;
    virtual long __stdcall GetDesc(SurfaceDesc*) = 0;
    virtual long __stdcall LockRect(MappedPixels*, void const*, unsigned) = 0;
    virtual long __stdcall UnlockRect() = 0;
};
struct Texture {
    virtual void __stdcall slot0() = 0;
    virtual void __stdcall slot1() = 0;
    virtual void __stdcall slot2() = 0;
    virtual void __stdcall slot3() = 0;
    virtual void __stdcall slot4() = 0;
    virtual void __stdcall slot5() = 0;
    virtual void __stdcall slot6() = 0;
    virtual void __stdcall slot7() = 0;
    virtual void __stdcall slot8() = 0;
    virtual void __stdcall slot9() = 0;
    virtual void __stdcall slot10() = 0;
    virtual void __stdcall slot11() = 0;
    virtual void __stdcall slot12() = 0;
    virtual void __stdcall slot13() = 0;
    virtual void __stdcall slot14() = 0;
    virtual void __stdcall slot15() = 0;
    virtual void __stdcall slot16() = 0;
    virtual void __stdcall slot17() = 0;
    virtual long __stdcall GetSurfaceLevel(unsigned,TextureLevel**) = 0;
};
extern "C" void *__cdecl clear_bytes(void*,int,unsigned);
void Surface::f_4cb160() {
    TextureLevel *level;
    texture->GetSurfaceLevel(0,&level);
    if (level) {
        SurfaceDesc description;
        MappedPixels mapped;
        level->GetDesc(&description);
        level->LockRect(&mapped,nullptr,0);
        clear_bytes(mapped.bits,0,mapped.pitch*description.height);
        level->UnlockRect();
        if(level) level->Release();
    }
}
