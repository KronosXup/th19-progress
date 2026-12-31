// Card catalog. Only numeric fields are used in these paths.
// Neither the localized text nor any rendering resource is present.
struct CardRecord {
    const char *unused_name;
    int id, kind, limit, frequency, normal, alternate, enabled;
};
static_assert(sizeof(CardRecord) == 32 && __builtin_offsetof(CardRecord, normal) == 20);
struct CardRef {
    u8 unknown[0x4c];
    const CardRecord *data;
};
extern "C" const CardRecord catalog[41];
extern "C" int page_width;
struct CardMenu {
    u8 before[0x1c0];
    int cursor;
    u8 gap[0x2ac - 0x1c4];
    Vec offset;
    u8 to_first[0x2fc - 0x2b8];
    int first, current, length;
    int list_ids[39];
    int count, selection;
    Handle root;
    Handle icons[512];
    Handle rows[258];
    CardRef *refs[512];
    int mode;
    __declspec(dllexport) int support_4e09b0(int id);
    __declspec(dllexport) int support_4e0ee0();
    inline const CardRecord *by_id(int id) const;
    static inline void discard(Handle &h, Manager *pool);
    __declspec(dllexport) int support_4e09f0(int option, const Vec *where);
    __declspec(dllexport) int support_4e0b20(const Vec *where, int position);
    __declspec(noinline) int support_4e0c60(const Vec *where, float width, float step, int signal);
    __declspec(dllexport) int support_4e0db0();
};
static_assert(__builtin_offsetof(CardMenu, rows) == 0xbb0 && __builtin_offsetof(CardMenu, refs) == 0xfb8 &&
              __builtin_offsetof(CardMenu, mode) == 0x17b8);
