#include "checks.h"
extern "C" {int bitmap_format=-1,bitmap_pitch;unsigned bitmap_width,bitmap_height;unsigned char* bitmap_data;}

#include "mask.h"
extern "C" {Guard allocation_guard; unsigned char *scratch_source, *scratch_live; unsigned scratch_limit,scratch_size,lock_count,unlock_count;
int __cdecl enter(Guard*g) noexcept {++lock_count;++g->depth;return 0;}
int __cdecl leave(Guard*g) noexcept {++unlock_count;--g->depth;return 0;}
__declspec(noreturn)void __cdecl raise_error(int){__fastfail(7);}
}
void* __cdecl operator new(unsigned size){if(size>scratch_limit||scratch_live||!scratch_source)__fastfail(6);scratch_size=size;return scratch_live=scratch_source;}
void __cdecl operator delete(void*p)noexcept{if(p!=scratch_live)__fastfail(6);scratch_live=nullptr;}
extern "C" __declspec(dllexport) void* __stdcall reserve_bitmap(unsigned bytes,unsigned){lock(allocation_guard);void*p=::operator new(bytes);leave(&allocation_guard);return p;}
extern "C" __declspec(dllexport) void* __cdecl copy_bitmap(void*dest,const void*src,unsigned n){u8*d=(u8*)dest;const u8*s=(const u8*)src;for(unsigned i=0;i<n;++i)d[i]=s[i];return dest;}

#include "formats.h"
extern "C" BitmapFormat glyph_formats[7]={
    {22,32,0,0xff0000,0xff00,0xff}, {21,32,0xff000000,0xff0000,0xff00,0xff},
    {24,16,0,0x7c00,0x03e0,0x1f}, {23,16,0,0xf800,0x07e0,0x1f},
    {25,16,0x8000,0x7c00,0x03e0,0x1f}, {26,16,0xf000,0x0f00,0x00f0,0x000f},
    {-1,0,0,0,0,0}
};

extern "C" {extern const wchar_t preferred_face_name[5]=L"\u30e1\u30a4\u30ea\u30aa";int preferred_face_found;}
