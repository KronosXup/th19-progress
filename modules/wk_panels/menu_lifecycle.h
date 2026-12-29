extern "C" void *__cdecl clear_bytes(void *,int,unsigned);
struct Selection {
    __declspec(dllexport) Selection *f_40a700();
    int position, other, count;
    int saved_position[16], saved_count[16], depth;
    int excluded[16], wrap, excluded_count;
    __declspec(dllexport) __declspec(noinline) int f_40a670(int target);
};
static_assert(sizeof(Selection)==0xd8);
struct MenuPos {float x,y,z;};
struct MenuBase {
    virtual void reserved0()=0;
    virtual void enable()=0;
    unsigned flags;
    Task *update,*draw;
    unsigned other;
    Selection choice;
};
static_assert(sizeof(MenuBase)==0xec && __builtin_offsetof(MenuBase,choice)==0x14);
struct MenuSmall:MenuBase {
    Clock first;
    MenuPos position;
    Clock second,third;
    __declspec(dllexport) int f_537580(const MenuPos *);
};
static_assert(__builtin_offsetof(MenuSmall,first)==0xec && __builtin_offsetof(MenuSmall,position)==0x100 && __builtin_offsetof(MenuSmall,second)==0x10c && __builtin_offsetof(MenuSmall,third)==0x120);
struct MenuLarge:MenuBase {
    unsigned char other_state[0x1c8-0xec];
    Clock first;
    MenuPos position;
    Clock second,third;
    __declspec(dllexport) int f_51aaf0(const MenuPos *);
};
static_assert(__builtin_offsetof(MenuLarge,first)==0x1c8 && __builtin_offsetof(MenuLarge,position)==0x1dc && __builtin_offsetof(MenuLarge,second)==0x1e8 && __builtin_offsetof(MenuLarge,third)==0x1fc);
