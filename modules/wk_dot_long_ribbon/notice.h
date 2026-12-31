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
struct Notifications {
    u8 prefix[0x4dd];
    u8 mode;
    u8 fields[0xc78 - 0x4de];
    Message messages[320];
    int count;
    unsigned color, shadow, first, second, scale, unknown, style, type;
    int layer, lifetime;
    unsigned p1, p2, mask, field, epoch;
    void submit(Message *item);
    __declspec(dllexport) void support_4e5750();
    __declspec(dllexport) void support_4e6c30(const MessagePoint *point, const char *text);
    __declspec(dllexport) __declspec(noinline) int support_4e6b60(int layer);
    __declspec(dllexport) int support_4e5800();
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
