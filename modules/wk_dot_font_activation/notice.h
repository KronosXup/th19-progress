// The queue stores at most 320 records and appends a bounded, null-terminated label.
struct MessagePoint {
    float x, y, z;
};
struct Message {
    char text[256];
    MessagePoint position;
    unsigned color, first, second, mask, reserved, scale, type, style;
    int layer, lifetime;
    unsigned p1, p2;
};
struct Notifications;
struct HookTicket;
struct HookLink{HookTicket* ticket;HookLink *next,*prev;void *owner;
 void insertAfter(HookLink* t){if(next){t->next=next;next->prev=t;}next=t;t->prev=this;}
};
using NotificationHandler=int(__cdecl *)(Notifications*);
struct HookTicket{int priority;unsigned flags;NotificationHandler run,onAdd;void(__cdecl* finish)(void*);HookLink link;Notifications* receiver;};
struct TaskChains{HookTicket update,draw;HookLink *current;int paused;int attach(bool,HookTicket*,int);};
struct TaskLock{unsigned opaque[11];int depth;};
extern "C" {extern TaskChains *textTaskChains;extern TaskLock textTaskLock;
int __cdecl lockText(TaskLock*) noexcept;int __cdecl unlockText(TaskLock*) noexcept;__declspec(noreturn) void __cdecl taskError(int);}
struct TextLink {
 TextSprite *sprite;TextLink *next,*previous;void *owner;
 void initialize(TextSprite *s){sprite=s;previous=nullptr;next=nullptr;owner=nullptr;}
};
struct TextClock{int previous,current;float fraction;int slot;unsigned state;};
struct TextSwitches{u8 active,visible,extra,style;u8 dirty[4];unsigned flags;u8 stop_when_paused,style_flags,index,flip,halted,camera,pad[7],viewport,scale,group;};
struct TextSprite {
 u8 beforeFile[0x20];int file,index;u8 toScale[0x54-0x28];struct Pair{float x,y;} stretch,secondary,grow,pivot;
 float width,height;u8 toRectangle[0x3ac-0x7c];float x0,y0,x1,y0_copy,x0_copy,y1,x1_copy,y1_copy,u,v;Matrix base,scaled;u8 toRange[0x494-0x454];float range_0,range_1;int modulus;float offset[3];u8 blue,green,red,alpha_value,secondColor[4];
 TextSwitches switches;u8 context[0x4e0-0x4d0];TextClock main,age;void* list;TextLink node,selected,other_node,children,sibling;
 void* deferred;unsigned pending;TextSprite *parent,*related;float delay;void* buffer;unsigned size,state,options;u8 toRendered[0x5b4-0x580];Matrix rendered;unsigned post,update,prepare,on_draw,on_delete,on_signal,on_hit,callback;u8 tail[0x634-0x614];
 void reset();
};
extern "C" const Matrix identity;
struct Notifications {
    unsigned taskState[2];HookTicket *updateHook,*primaryHook; TextSprite sprites[2];
    Message messages[320];
    int count;
    unsigned color, shadow, first, second, scale, unknown, style, type;
    int layer, lifetime;
    unsigned p1, p2, mask, field, epoch;
    Bank* font;unsigned fontState[2];HookTicket* extra[4];
    __declspec(dllexport) int f_4e7430();
    void submit(Message *item);
    __declspec(dllexport) void f_4e5750();
    __declspec(dllexport) void f_4e6c30(const MessagePoint *point, const char *text);
    __declspec(dllexport) __declspec(noinline) int f_4e6b60(int layer);
    __declspec(dllexport) int f_4e5800();
    __forceinline int overlay();
};
struct Choice {
    int current;
    u8 metadata[0x90 - 4];
    int rows[17];
    int length;
};
struct Displacement {
    float x, y;
};
extern "C" {
extern float text_scale;
extern Notifications *notifications;
extern const Displacement displacement[10];
void __stdcall project_view(Transforms *, ViewRect *);
int __cdecl text_copy(char *, unsigned, const char *);
}
static_assert(sizeof(Transforms) == 0x18c && __builtin_offsetof(Graphics, views) == 0x2d4 &&
              __builtin_offsetof(Graphics, selected) == 0x904);
static_assert(sizeof(Message) == 0x13c && __builtin_offsetof(Notifications, count) == 0x19778 &&
              __builtin_offsetof(Notifications, epoch) == 0x197b4);

extern "C" {
HookTicket* __stdcall createTextJob(NotificationHandler);
__declspec(dllexport) int __stdcall insertTextUpdate(HookTicket*,int);
__declspec(dllexport) int __stdcall insertTextDraw(HookTicket*,int);
Bank* __stdcall loadTextBank(int,const char *);
extern int assetError;void __cdecl reportAsset(int*,const char*,...);
extern const char font640[],font960[],font1280[],brokenFont[];
}
static_assert(sizeof(TextSprite)==0x634&&__builtin_offsetof(Notifications,font)==0x197b8);
