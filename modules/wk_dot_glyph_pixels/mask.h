#pragma once
using u16=unsigned short;using u8=unsigned char;
extern "C" {extern int bitmap_format,bitmap_pitch;extern unsigned bitmap_width,bitmap_height;extern u8 *bitmap_data;}
struct Guard{unsigned state[11];int depth;};
extern "C" {extern Guard allocation_guard;int __cdecl enter(Guard*) noexcept;int __cdecl leave(Guard*) noexcept;__declspec(noreturn)void __cdecl raise_error(int);}
void* __cdecl operator new(unsigned);void __cdecl operator delete(void*) noexcept;
inline void lock(Guard&g){if(enter(&g))raise_error(5);if(g.depth==0x7fffffff){--g.depth;raise_error(6);}}
extern "C" __declspec(dllexport) void* __cdecl copy_bitmap(void*,const void*,unsigned);
extern "C" __declspec(dllexport) void* __stdcall reserve_bitmap(unsigned,unsigned);
inline void release_bitmap(void*p){if(p){lock(allocation_guard);::operator delete(p);leave(&allocation_guard);}}
