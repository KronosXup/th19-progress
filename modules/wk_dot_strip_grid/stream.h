using u8=unsigned char; using u32=unsigned;
struct StageVertex {
    float x,y,z,rhw;
    u32 color;
    float u,v;
};
static_assert(sizeof(StageVertex)==28);
struct StripGrid;
struct StripDrawItem {
    u8 prefix[0x570];
    StageVertex *vertices;
    u8 tail[0x620-0x574];
    StripGrid *grid;
};
struct StripGrid {
    int rows,columns;
    void *reserved[2];
    StripDrawItem **strips;
    StageVertex *vertices;
    __declspec(dllexport) void f_505940();
};
static_assert(__builtin_offsetof(StripDrawItem,vertices)==0x570 && __builtin_offsetof(StripGrid,strips)==0x10 && __builtin_offsetof(StripGrid,vertices)==0x14);

static_assert(__builtin_offsetof(StripDrawItem,grid)==0x620);
