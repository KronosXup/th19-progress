struct Vec {
    float x, y, z;
};
struct Word {
    unsigned value;
    __declspec(dllexport) Word *f_406780() {
        value = 0;
        return this;
    }
    __declspec(dllexport) void f_407c80(unsigned n) { value = n; }
    __declspec(dllexport) unsigned f_40ea90() const { return value; }
};
struct WordArea {
    Word fields[64];
    __declspec(dllexport) Word *f_40eaa0(unsigned index) { return &fields[index]; }
};
struct Index {
    unsigned stamp, number;
    __declspec(dllexport) bool f_4080f0(unsigned id) const { return number == id; }
};
struct FieldPair {
    float x, y;
    __declspec(noinline) float __fastcall f_407390(const FieldPair &v) const;
};
struct Focus {
    u8 head[0x614];
    Vec point;
    __declspec(dllexport) void f_407c60(const Vec &p) { point = p; }
};
struct PlayerState {
    u8 head[0x68c];
    Vec position;
    __declspec(dllexport) Vec *f_408100() { return &position; }
};
struct PhaseData {
    u8 head[0x1a0];
    int numeric;
};
struct Timeline {
    u8 head[0x310];
    PhaseData *active;
    __declspec(dllexport) int f_4080d0() const { return active != nullptr; }
};
struct TeamState {
    u8 head[0x10];
    int field;
};
struct ViewportState {
    u8 head[0x48];
    float setting;
    u8 other[0x81570c - 0x4c];
    int field;
    __declspec(noinline) void f_40f7e0(float amount);
};
struct BulletControl {
    u8 head[0x7c];
    unsigned before : 3;
    unsigned disabled : 1;
    unsigned pending : 1;
    unsigned other : 3;
    unsigned capture : 1;
    unsigned more : 23;
    __declspec(dllexport) void f_40f760(unsigned enabled) { capture = enabled; }
    __declspec(dllexport) void f_40f790() { disabled = 1; }
};
struct Combat {
    u8 head[0x35fc];
    int field;
};
struct SwitchWord {
    Word id;
    u8 prefix[0x18 - 4];
    unsigned value : 1;
    unsigned other : 31;
    __declspec(dllexport) void f_40f7a0(unsigned x) { value = x; }
};
struct Interrupt {
    int at;
    unsigned arg;
    char label[64], alternate[64];
};
struct Condition {
    u8 head[12];
    u32 flags;
    __declspec(dllexport) int f_40f8f0() const { return (flags & 0x60) == 0x40; }
    __declspec(dllexport) void f_410040(unsigned amount);
};
struct StoryProgress {
    unsigned __int64 points;
    u8 before_difficulty[0x190 - sizeof(points)];
    int rank;
    int mode;
    u8 to_stage[0x9c0 - 0x198];
    int stage;
    __declspec(dllexport) int difficulty();
};
extern "C" {
extern Timeline *timeline;
extern Combat *combat;
extern StoryProgress score;
int __cdecl copy_text(char *, unsigned, const char *);
}
static_assert(sizeof(Interrupt) == 0x88 && sizeof(SwitchWord) == 0x1c);
