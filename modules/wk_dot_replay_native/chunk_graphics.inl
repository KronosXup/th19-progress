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
    virtual void __stdcall slot12() = 0;
    virtual void __stdcall slot13() = 0;
    virtual void __stdcall slot14() = 0;
    virtual void __stdcall slot15() = 0;
    virtual void __stdcall slot16() = 0;
    virtual long __stdcall GetLevelDesc(unsigned,SurfaceDesc*)=0;
    virtual long __stdcall GetSurfaceLevel(unsigned,TextureLevel**) = 0;
    virtual void __stdcall slot19()=0;virtual void __stdcall slot20()=0;virtual long __stdcall AddDirtyRect(const void*)=0;
};
inline void Surface::create(u32 w, u32 h) {
    flags |= 1;
    graphics.device->CreateTexture(w, h, 1, 1, 21, 0, &texture, nullptr);
    bytes_per_pixel = graphics.present.format == 21 ? 4 : 2;
}
__declspec(dllexport) int __stdcall create_render_target(Surface *target, u32 width, u32 height) {
    target->create(width, height);
    return 0;
}
#include "texture_api.h"
__declspec(dllexport) unsigned __stdcall create_texture_surface(Surface *dst,unsigned width,unsigned height,unsigned format) {
    dst->flags &= ~1u;
    d3dx_create_texture(graphics.device,width,height,1,0,animation_d3d_format[format],1,&dst->texture);
    dst->bytes_per_pixel=animation_format_size[format];
    return dst->bytes_per_pixel*width*height;
}
struct PixelARGB8 {unsigned char b,g,r,a;};
struct Pixel1555 {unsigned short b:5,g:5,r:5,a:1;};
struct Pixel4444 {unsigned short b:4,g:4,r:4,a:4;};
struct Pixel8332 {unsigned short b:2,g:3,r:3,a:8;};
static_assert(sizeof(PixelARGB8)==4 && sizeof(Pixel1555)==2 && sizeof(Pixel4444)==2 && sizeof(Pixel8332)==2);
void accumulate_argb8(unsigned rgb[3],PixelARGB8 const& p,unsigned &count) { if(rgb && p.a) {rgb[0]+=p.r;rgb[1]+=p.g;rgb[2]+=p.b;++count;} }
void collect_1555(unsigned rgb[3],Pixel1555 const& p,unsigned &count) { if(rgb && p.a) {rgb[0]+=p.r;rgb[1]+=p.g;rgb[2]+=p.b;++count;} }
void collect_4444(unsigned rgb[3],Pixel4444 const& p,unsigned &count) { if(rgb && p.a) {rgb[0]+=p.r;rgb[1]+=p.g;rgb[2]+=p.b;++count;} }
void collect_8332(unsigned rgb[3],Pixel8332 const& p,unsigned &count) { if(rgb && p.a) {rgb[0]+=p.r;rgb[1]+=p.g;rgb[2]+=p.b;++count;} }
void Manager::repair_transparent_neighbors(Texture *texture) {
    TextureLevel *level=nullptr;
    texture->GetSurfaceLevel(0,&level);
    if(!level) return;
    SurfaceDesc desc;
    MappedPixels lock;
    level->GetDesc(&desc);
    level->LockRect(&lock,nullptr,0);
    switch(desc.format) {
    case 0:case 21:{    for (unsigned y=0;y<desc.height;++y) {
        PixelARGB8 *row=reinterpret_cast<PixelARGB8*>(static_cast<unsigned char*>(lock.bits)+y*lock.pitch);
        for (unsigned x=0;x<desc.width;++x) {
            PixelARGB8 &v=row[x];
            if (v.a==0) {
                int stride=lock.pitch/static_cast<int>(sizeof(PixelARGB8));
                unsigned rgb[3]={};unsigned count=0;
                if(x) accumulate_argb8(rgb,(&v)[-1],count);
                if(x<desc.width-1) accumulate_argb8(rgb,(&v)[1],count);
                if(y) accumulate_argb8(rgb,(&v)[-stride],count);
                if(y<desc.height-1) accumulate_argb8(rgb,(&v)[stride],count);
                if(count>1) {rgb[0]/=count;rgb[1]/=count;rgb[2]/=count;} v.r=rgb[0];v.g=rgb[1];v.b=rgb[2];
            }
        }
    }
}break;
    case 25:{    for (unsigned y=0;y<desc.height;++y) {
        Pixel1555 *row=reinterpret_cast<Pixel1555*>(static_cast<unsigned char*>(lock.bits)+y*lock.pitch);
        for (unsigned x=0;x<desc.width;++x) {
            Pixel1555 &v=row[x];
            if (v.a==0) {
                int stride=lock.pitch/static_cast<int>(sizeof(Pixel1555));
                unsigned rgb[3]={};unsigned count=0;
                if(x) collect_1555(rgb,(&v)[-1],count);
                if(x<desc.width-1) collect_1555(rgb,(&v)[1],count);
                if(y) collect_1555(rgb,(&v)[-stride],count);
                if(y<desc.height-1) collect_1555(rgb,(&v)[stride],count);
                if(count>1) {rgb[0]/=count;rgb[1]/=count;rgb[2]/=count;} v.r=rgb[0];v.g=rgb[1];v.b=rgb[2];
            }
        }
    }
}break;
    case 26:{    for (unsigned y=0;y<desc.height;++y) {
        Pixel4444 *row=reinterpret_cast<Pixel4444*>(static_cast<unsigned char*>(lock.bits)+y*lock.pitch);
        for (unsigned x=0;x<desc.width;++x) {
            Pixel4444 &v=row[x];
            if (v.a==0) {
                int stride=lock.pitch/static_cast<int>(sizeof(Pixel4444));
                unsigned rgb[3]={};unsigned count=0;
                if(x) collect_4444(rgb,(&v)[-1],count);
                if(x<desc.width-1) collect_4444(rgb,(&v)[1],count);
                if(y) collect_4444(rgb,(&v)[-stride],count);
                if(y<desc.height-1) collect_4444(rgb,(&v)[stride],count);
                if(count>1) {rgb[0]/=count;rgb[1]/=count;rgb[2]/=count;} v.r=rgb[0];v.g=rgb[1];v.b=rgb[2];
            }
        }
    }
}break;
    case 29:{    for (unsigned y=0;y<desc.height;++y) {
        Pixel8332 *row=reinterpret_cast<Pixel8332*>(static_cast<unsigned char*>(lock.bits)+y*lock.pitch);
        for (unsigned x=0;x<desc.width;++x) {
            Pixel8332 &v=row[x];
            if (v.a==0) {
                int stride=lock.pitch/static_cast<int>(sizeof(Pixel8332));
                unsigned rgb[3]={};unsigned count=0;
                if(x) collect_8332(rgb,(&v)[-1],count);
                if(x<desc.width-1) collect_8332(rgb,(&v)[1],count);
                if(y) collect_8332(rgb,(&v)[-stride],count);
                if(y<desc.height-1) collect_8332(rgb,(&v)[stride],count);
                if(count>1) {rgb[0]/=count;rgb[1]/=count;rgb[2]/=count;} v.r=rgb[0];v.g=rgb[1];v.b=rgb[2];
            }
        }
    }
}break;
    }
    level->UnlockRect();
    level->Release();
}
using LoadSurfaceMemory=long (__stdcall*)(TextureLevel*,void const*,void const*,void const*,unsigned,void const*,unsigned,unsigned,void*);
extern "C" {extern LoadSurfaceMemory d3dx_load_surface_memory;}
