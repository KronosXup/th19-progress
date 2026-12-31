#include "checks.h"
#include "graphics.h"
extern "C" {
Graphics graphics;
Anm *animation;
int _fltused;
}

extern "C" {
float text_scale;
Notifications *notifications;
const Displacement displacement[10] = {{2, 0}, {-1, 2}, {0, 2},  {3, 1}, {-3, -1},
                                       {2, 3}, {-2, 2}, {0, -4}, {2, 0}, {2, 0}};
void __stdcall project_view(Transforms *, ViewRect *) { __fastfail(7); }
int __cdecl text_copy(char *dst, unsigned capacity, const char *source) {
    if (!dst || !capacity || !source)
        __fastfail(7);
    for (unsigned i = 0; i < capacity; i++) {
        char value = source[i];
        dst[i] = value;
        if (!value)
            return 0;
    }
    __fastfail(7);
    return 1;
}
}
void Notifications::submit(Message *) { __fastfail(7); }

extern "C" {
int assetError;
extern const char font640[]="ascii.anm",font960[]="ascii_960.anm",font1280[]="ascii1280.anm",brokenFont[]="\203\146\201\133\203\136\202\252\211\363\202\352\202\304\202\242\202\334\202\267\015\012";
struct TextServices {
HookTicket*(__stdcall* create)(NotificationHandler);int(__stdcall* update)(HookTicket*,int);int(__stdcall* draw)(HookTicket*,int);
Bank*(__stdcall* load)(int,const char*);void(__cdecl* error)(int*,const char*);void(__cdecl* reset)(TextSprite*);
int(__thiscall* install)(Bank*,TextSprite*,int);
};TextServices textServices;
HookTicket* __stdcall createTextJob(NotificationHandler cb){return textServices.create(cb);}
Bank* __stdcall loadTextBank(int slot,const char*name){return textServices.load(slot,name);}
void __cdecl reportAsset(int*x,const char*s,...){textServices.error(x,s);}
}
void resetText(TextSprite*s){textServices.reset(s);}


extern "C" const Matrix identity={{1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1}};

extern "C" {TaskChains *textTaskChains;TaskLock textTaskLock;
unsigned long __readfsdword(unsigned long);
long _InterlockedCompareExchange(long volatile*, long, long);
long _InterlockedExchange(long volatile*, long);
int __cdecl lockText(TaskLock* lock) noexcept {
    const unsigned id = __readfsdword(0x24);
    const long key = id ? static_cast<long>(id) : -1;
    volatile long* word = reinterpret_cast<volatile long*>(&lock->opaque[2]);
    for (;;) {
        const long before = _InterlockedCompareExchange(word, key, 0);
        if (!before) {
            lock->opaque[10] = id;
            lock->depth = 1;
            return 0;
        }
        if (before == key) {
            if (lock->opaque[0] != 1 && !(lock->opaque[0] & 0x100)) return 3;
            if (lock->depth == 0x7fffffff) return 3;
            ++lock->depth;
            return 0;
        }
    }
}
int __cdecl unlockText(TaskLock* lock) noexcept {
    if (lock->depth <= 0) return 3;
    if (--lock->depth == 0) {
        lock->opaque[10] = ~0u;
        _InterlockedExchange(reinterpret_cast<volatile long*>(&lock->opaque[2]),0);
    }
    return 0;
}
__declspec(noreturn) void __cdecl taskError(int){__fastfail(7);}
}
