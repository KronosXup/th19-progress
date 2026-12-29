// Device objects and data for isolated x86 input calls. The OS interfaces are external.
#include "inputs.h"
extern "C" {
Controller* manager;

Pair* pair;
Input* input_view[4];
u32 system_flags;
Mutex input_lock;
void* app_handle;
void* window_handle;
Hardware* axis_target;
PadInfo caps;
}
namespace data_format {
// Offset, kind and aspect belong to the device packet, not to the executable layout.
struct Field {
    const Guid* object;
    u32 offset, kind, aspect;
};
static_assert(sizeof(Field)==16);
constexpr Guid element(u32 id) { return {id,0x11cfc9f3u,0x4544c7bfu,0x5453u}; }
constexpr Guid key{0x55728220u,0x11cfd33cu,0x4544c7bfu,0x5453u};
constexpr Guid axis[] = {
    element(0xa36d02e0), element(0xa36d02e1), element(0xa36d02e2),
    element(0xa36d02f4), element(0xa36d02f5), element(0xa36d02e3),
    element(0xa36d02e4)
};
constexpr Guid hat=element(0xa36d02f2);
struct Keyboard {
    Field fields[256];
    constexpr Keyboard() : fields{} {
        for (unsigned i=0;i<256;i++) fields[i]={&key,i,0x8000000cu|(i<<8),0};
    }
};
struct Joystick {
    Field fields[164];
    constexpr Joystick() : fields{} {
        // Position, velocity, acceleration and force. Sliders share their position offsets.
        for (unsigned i=0;i<8;i++) {
            const Guid* id=&axis[i<6 ? i : 6];
            fields[i]={id,4*i,0x80ffff03u,0x100};
            for (unsigned group=0;group<3;group++) {
                const auto offset=i<6 ? 176+32*group+4*i : 4*i;
                fields[140+8*group+i]={id,offset,0x80ffff03u,0x200+0x100*group};
            }
        }
        for (unsigned i=0;i<4;i++) fields[8+i]={&hat,32+4*i,0x80ffff10u,0};
        for (unsigned i=0;i<128;i++) fields[12+i]={nullptr,48+i,0x80ffff0cu,0};
    }
};
constexpr Keyboard keyboard{};
constexpr Joystick joystick{};
}
extern "C" {
u32 format_keys[6]={24,16,2,256,256,reinterpret_cast<u32>(&data_format::keyboard)};
u32 format_pad[6]={24,16,1,272,164,reinterpret_cast<u32>(&data_format::joystick)};
u8 logger;
Guid di_guid = {0xbf798031, 0x4da2483a, 0x645d99aa, 0x009736ed},
     kb_guid = {0x6f1d2b61, 0x11cfd5a0, 0x4544c7bf, 0x00005453};
// Narrow strings use the CP932 encoding of the original log interface.
char di_absent[128] = "DirectInput \202\252\216g\227p\202\305\202\253\202\334\202\271\202\361\r\n";
char kb_absent[128] = "DirectInput \202\252\216g\227p\202\305\202\253\202\334\202\271\202\361\r\n";
char kb_invalid[128] = "DirectInput SetDataFormat \202\252\216g\227p\202\305\202\253\202\334\202\271\202\361\r\n";
char kb_error[128] = "DirectInput SetCooperativeLevel \202\252\216g\227p\202\305\202\253\202\334\202\271\202\361\r\n";
char di_ok[128] = "DirectInput \202\315\220\263\217\355\202\311\217\211\212\372\211\273\202\263\202\352\202\334\202\265\202\275\r\n";
char input_note[128] = "\227L\214\370\202\310\203p\203b\203h\202\360\224\255\214\251\202\265\202\334\202\265\202\275\r\n";
// The API exposes char*, but the lookup tables are never edited.
static char key_names_text[256][10] = {
    "*0", "MouseL", "MouseR", "*3", "MouseM", "MouseX1", "MouseX2", "*7",
    "BackSpace", "Tab", "*10", "*11", "Clear", "Enter", "*14", "*15",
    "Shift", "Ctrl", "Alt", "Pause", "Caps", "Kana", "*22", "*23",
    "*24", "*25", "*26", "Esc", "Convt", "NonConv", "*30", "*31",
    "Space", "PageUp", "PageDown", "End", "Home", "Left", "Up", "Right",
    "Down", "Select", "Print", "Execute", "SnapShot", "Insert", "Del", "Help",
    "0", "1", "2", "3", "4", "5", "6", "7",
    "8", "9", "*58", "*59", "*60", "*61", "*62", "*63",
    "*64", "A", "B", "C", "D", "E", "F", "G",
    "H", "I", "J", "K", "L", "M", "N", "O",
    "P", "Q", "R", "S", "T", "U", "V", "W",
    "X", "Y", "Z", "LWin", "RWin", "App", "*94", "Sleep",
    "Num0", "Num1", "Num2", "Num3", "Num4", "Num5", "Num6", "Num7",
    "Num8", "Num9", "Num*", "Num+", "Separator", "Num-", "Num.", "Num/",
    "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8",
    "F9", "F10", "F11", "F12", "F13", "F14", "F15", "F16",
    "F17", "F18", "F19", "F20", "F21", "F22", "F23", "F24",
    "*136", "*137", "*138", "*139", "*140", "*141", "*142", "*143",
    "NumLock", "Scroll", "*146", "*147", "*148", "*149", "*150", "*151",
    "*152", "*153", "*154", "*155", "*156", "*157", "*158", "*159",
    "*160", "*161", "*162", "*163", "*164", "*165", "*166", "*167",
    "*168", "*169", "*170", "*171", "*172", "*173", "*174", "*175",
    "*176", "*177", "*178", "*179", "*180", "*181", "*182", "*183",
    "*184", "*185", "OEM1", "PLUS", "COMMA", "MINUS", "PERIOD", "OEM2",
    "OEM3", "*193", "*194", "*195", "*196", "*197", "*198", "*199",
    "*200", "*201", "*202", "*203", "*204", "*205", "*206", "*207",
    "*208", "*209", "*210", "*211", "*212", "*213", "*214", "*215",
    "*216", "*217", "*218", "OEM4", "OEM5", "OEM6", "OEM7", "OEM8",
    "*224", "*225", "OEM102", "*227", "*228", "*229", "*230", "*231",
    "*232", "*233", "*234", "*235", "*236", "*237", "*238", "*239",
    "*240", "*241", "*242", "*243", "*244", "*245", "*246", "*247",
    "*248", "*249", "*250", "*251", "*252", "*253", "*254", "*255",
};
char* key_names[256] = {
    key_names_text[0], key_names_text[1], key_names_text[2], key_names_text[3], key_names_text[4],
    key_names_text[5], key_names_text[6], key_names_text[7], key_names_text[8], key_names_text[9],
    key_names_text[10], key_names_text[11], key_names_text[12], key_names_text[13], key_names_text[14],
    key_names_text[15], key_names_text[16], key_names_text[17], key_names_text[18], key_names_text[19],
    key_names_text[20], key_names_text[21], key_names_text[22], key_names_text[23], key_names_text[24],
    key_names_text[25], key_names_text[26], key_names_text[27], key_names_text[28], key_names_text[29],
    key_names_text[30], key_names_text[31], key_names_text[32], key_names_text[33], key_names_text[34],
    key_names_text[35], key_names_text[36], key_names_text[37], key_names_text[38], key_names_text[39],
    key_names_text[40], key_names_text[41], key_names_text[42], key_names_text[43], key_names_text[44],
    key_names_text[45], key_names_text[46], key_names_text[47], key_names_text[48], key_names_text[49],
    key_names_text[50], key_names_text[51], key_names_text[52], key_names_text[53], key_names_text[54],
    key_names_text[55], key_names_text[56], key_names_text[57], key_names_text[58], key_names_text[59],
    key_names_text[60], key_names_text[61], key_names_text[62], key_names_text[63], key_names_text[64],
    key_names_text[65], key_names_text[66], key_names_text[67], key_names_text[68], key_names_text[69],
    key_names_text[70], key_names_text[71], key_names_text[72], key_names_text[73], key_names_text[74],
    key_names_text[75], key_names_text[76], key_names_text[77], key_names_text[78], key_names_text[79],
    key_names_text[80], key_names_text[81], key_names_text[82], key_names_text[83], key_names_text[84],
    key_names_text[85], key_names_text[86], key_names_text[87], key_names_text[88], key_names_text[89],
    key_names_text[90], key_names_text[91], key_names_text[92], key_names_text[93], key_names_text[94],
    key_names_text[95], key_names_text[96], key_names_text[97], key_names_text[98], key_names_text[99],
    key_names_text[100], key_names_text[101], key_names_text[102], key_names_text[103], key_names_text[104],
    key_names_text[105], key_names_text[106], key_names_text[107], key_names_text[108], key_names_text[109],
    key_names_text[110], key_names_text[111], key_names_text[112], key_names_text[113], key_names_text[114],
    key_names_text[115], key_names_text[116], key_names_text[117], key_names_text[118], key_names_text[119],
    key_names_text[120], key_names_text[121], key_names_text[122], key_names_text[123], key_names_text[124],
    key_names_text[125], key_names_text[126], key_names_text[127], key_names_text[128], key_names_text[129],
    key_names_text[130], key_names_text[131], key_names_text[132], key_names_text[133], key_names_text[134],
    key_names_text[135], key_names_text[136], key_names_text[137], key_names_text[138], key_names_text[139],
    key_names_text[140], key_names_text[141], key_names_text[142], key_names_text[143], key_names_text[144],
    key_names_text[145], key_names_text[146], key_names_text[147], key_names_text[148], key_names_text[149],
    key_names_text[150], key_names_text[151], key_names_text[152], key_names_text[153], key_names_text[154],
    key_names_text[155], key_names_text[156], key_names_text[157], key_names_text[158], key_names_text[159],
    key_names_text[160], key_names_text[161], key_names_text[162], key_names_text[163], key_names_text[164],
    key_names_text[165], key_names_text[166], key_names_text[167], key_names_text[168], key_names_text[169],
    key_names_text[170], key_names_text[171], key_names_text[172], key_names_text[173], key_names_text[174],
    key_names_text[175], key_names_text[176], key_names_text[177], key_names_text[178], key_names_text[179],
    key_names_text[180], key_names_text[181], key_names_text[182], key_names_text[183], key_names_text[184],
    key_names_text[185], key_names_text[186], key_names_text[187], key_names_text[188], key_names_text[189],
    key_names_text[190], key_names_text[191], key_names_text[192], key_names_text[193], key_names_text[194],
    key_names_text[195], key_names_text[196], key_names_text[197], key_names_text[198], key_names_text[199],
    key_names_text[200], key_names_text[201], key_names_text[202], key_names_text[203], key_names_text[204],
    key_names_text[205], key_names_text[206], key_names_text[207], key_names_text[208], key_names_text[209],
    key_names_text[210], key_names_text[211], key_names_text[212], key_names_text[213], key_names_text[214],
    key_names_text[215], key_names_text[216], key_names_text[217], key_names_text[218], key_names_text[219],
    key_names_text[220], key_names_text[221], key_names_text[222], key_names_text[223], key_names_text[224],
    key_names_text[225], key_names_text[226], key_names_text[227], key_names_text[228], key_names_text[229],
    key_names_text[230], key_names_text[231], key_names_text[232], key_names_text[233], key_names_text[234],
    key_names_text[235], key_names_text[236], key_names_text[237], key_names_text[238], key_names_text[239],
    key_names_text[240], key_names_text[241], key_names_text[242], key_names_text[243], key_names_text[244],
    key_names_text[245], key_names_text[246], key_names_text[247], key_names_text[248], key_names_text[249],
    key_names_text[250], key_names_text[251], key_names_text[252], key_names_text[253], key_names_text[254],
    key_names_text[255],
};
static char pad_names_text[12][10] = {
    "A", "B", "X", "Y", "LB", "RB", "LT", "RT",
    "L_THUMB", "R_THUMB", "START", "BACK",
};
char* pad_names[12] = {
    pad_names_text[0], pad_names_text[1], pad_names_text[2], pad_names_text[3], pad_names_text[4],
    pad_names_text[5], pad_names_text[6], pad_names_text[7], pad_names_text[8], pad_names_text[9],
    pad_names_text[10], pad_names_text[11],
};
char button_text[16] = "Button %d", button_buf[10];
int controller_assignment[2];
Bindings key_layouts[2][5];
void __cdecl report(void*, const char*, ...) {}
// This module only asks for one bounded decimal substitution ("Button %d").
int __cdecl short_text(char* dst, unsigned capacity, const char* pattern, ...) {
    if (!dst || !capacity || !pattern) return -1;
    va_list args;
    __crt_va_start(args,pattern);
    int number=__crt_va_arg(args,int);
    __crt_va_end(args);
    unsigned used=0;
    while (*pattern && *pattern!='%') {
        if (used+1<capacity) dst[used]=*pattern;
        ++used; ++pattern;
    }
    if (pattern[0]!='%' || pattern[1]!='d' || pattern[2]) { dst[0]=0; return -1; }
    unsigned n=static_cast<unsigned>(number);
    if (number<0) {
        if (used+1<capacity) dst[used]='-';
        ++used; n=0u-n;
    }
    char digits[10];
    unsigned length=0;
    do {
        digits[length++]=char('0'+n%10);
        n/=10;
    } while(n);
    while(length) {
        --length;
        if(used+1<capacity) dst[used]=digits[length];
        ++used;
    }
    dst[used<capacity?used:capacity-1]=0;
    return used<capacity ? static_cast<int>(used) : -1;
}
}

extern "C" {
Guid locator_cls = {0x4590f811, 0x11d01d3a, 0xaa001f89, 0x242e4b00},
     locator_iid = {0xdc12a687, 0x11cf737f, 0xaa004d88, 0x242e4b00};
const wchar_t ns_text[] = L"\\\\.\\root\\cimv2", class_text[] = L"Win32_PNPEntity",
              property_text[] = L"DeviceID", interface_mark[] = L"IG_", vendor_mark[] = L"VID_",
              vendor_format[] = L"VID_%4X", product_mark[] = L"PID_",
              product_format[] = L"PID_%4X";
// Two device-id formats use a literal prefix followed by one width-limited hex value.
int __cdecl read_hex(const wchar_t* text, const wchar_t* format, ...) {
    if (!text || !format) return 0;
    va_list args;
    __crt_va_start(args,format);
    unsigned* result=__crt_va_arg(args,unsigned*);
    __crt_va_end(args);
    while (*format && *format!=L'%') if (*format++!=*text++) return 0;
    if (!result || *format++!=L'%') return 0;
    unsigned limit=0;
    while (*format>=L'0' && *format<=L'9') {
        limit=limit*10+unsigned(*format++-L'0');
        if(limit>8) return 0;
    }
    if ((*format!=L'X' && *format!=L'x') || format[1] || !limit) return 0;
    unsigned value=0,read=0;
    while (*text==L' ' || *text==L'\t') ++text;
    while (read<limit) {
        wchar_t c=*text++;
        if(c>=L'0' && c<=L'9') value=16*value+(c-L'0');
        else if(c>=L'a' && c<=L'f') value=16*value+(c-L'a'+10);
        else if(c>=L'A' && c<=L'F') value=16*value+(c-L'A'+10);
        else break;
        ++read;
    }
    if(!read)return 0;
    *result=value;
    return 1;
}
const wchar_t* __cdecl find_text(const wchar_t* text, const wchar_t* pattern) {
    if(!text || !pattern) return nullptr;
    if(!*pattern) return text;
    for (;*text;++text) {
        unsigned i=0;
        while(pattern[i] && pattern[i]==text[i]) ++i;
        if(!pattern[i]) return text;
    }
    return nullptr;
}
}
extern "C" void* __cdecl memset(void* dst, int, unsigned);
#pragma function(memset)
extern "C" void* __cdecl memset(void* dst, int value, unsigned count) {
    auto* bytes = static_cast<volatile unsigned char*>(dst);
    for (unsigned i = 0; i < count; ++i) {
        bytes[i] = static_cast<unsigned char>(value);
    }
    return dst;
}
extern "C" {
short dead_x, dead_y;
u8 is_active;
u32 pad_buttons[12] = {0x1000,  0x2000,  0x4000, 0x8000, 0x100, 0x200,
                       0x10000, 0x20000, 0x40,   0x80,   0x10,  0x20};
}

// Key editor, keyboard state and clip input services.
namespace InputTools {
extern "C" {
signed char typing[256], previous_keys[256], differences[256], repeats[256];
u8 direct_keys[256];
int mode_index, mode_option;
void* in_session;
void __cdecl end_stream();
}
struct Notice {
    struct Request {
        int id;
        unsigned count;
        int values[128];
    };
    struct Status {
        void* buffer;
        int lifetime;
        int remaining[3];
        unsigned was_playing;
    };
    u8 prefix[0x1c];
    Request requests[12];
    u8 middle[0x208];
    Status state[90];
    u8 gap[0x2634-0x22f4];
    struct Command { unsigned kind; int parameter, progress; char name[256]; };
    Command commands[31];
    void press(int, int);
};
static_assert(__builtin_offsetof(Notice,commands)==0x2634 && sizeof(Notice)==0x46a8);
static_assert(sizeof(Notice::Request) == 0x208 && sizeof(Notice::Status) == 0x18);
static_assert(__builtin_offsetof(Notice, state) == 0x1a84);
extern "C" {
Notice notice;
}
// This queue only records IDs, counts and parameters. It does not access an audio device.
// Only the 16-bit lifetime used by press is identified in these 20-byte parameter rows.
struct NoticeDescriptor {
    short before[5], lifetime, after[4];
    constexpr NoticeDescriptor(short ticks) : before{}, lifetime(ticks), after{} {}
};
static_assert(sizeof(NoticeDescriptor)==20 && __builtin_offsetof(NoticeDescriptor,lifetime)==10);
extern "C" const NoticeDescriptor notice_descriptors[90] = {
      0,   0,   5,   5, 100, 100, 100,  50,  50,  50,
    100, 100,  10,  10, 100,  50,  50,  50, 100,   0,
      0,   0,  20,  20,  20,  50,  50,  50, 100,  20,
     20,  20,  90,  50, 100, 100,   0, 100, 100, 100,
    100, 100, 100, 100, 100, 100, 100, 100, 100, 100,
      0,   0,   0,   0,   0, 100,   0, 100, 100, 100,
    100, 100, 100, 100, 100,   5,   5, 100, 100,   5,
    100, 100,   0,   0,   0, 100, 100, 100, 100, 100,
    100, 100, 100, 100, 100, 100, 100, 100,   0,   0,
};
void Notice::press(int id, int parameter) {
    if (unsigned(id) >= 90) return;
    const int lifetime = notice_descriptors[id].lifetime;
    unsigned index = 0;
    for (auto& row : requests) {
        if (row.id < 0) break;
        if (row.id == id) {
            if (row.count < 60) {
                row.values[row.count] = parameter;
                ++row.count;
            }
            return;
        }
        ++index;
    }
    if (index >= 12) return;
    auto& row = requests[index];
    row.id = id;
    row.values[0] = parameter;
    row.count = 1;
    state[id].lifetime = lifetime;
}

} // namespace InputTools
extern "C" __declspec(noreturn) void __cdecl __report_rangecheckfailure() {
    for (;;) {
    }
}

// The worker owns a native thread handle and its id. Closing the handle releases ownership;
// waiting for completion is a separate operation. Only a local emulator calls these functions.
extern "C" {
__declspec(dllimport) int __stdcall CloseHandle(void*);
__declspec(dllimport) unsigned long __stdcall GetCurrentThreadId();
__declspec(dllimport) unsigned long __stdcall WaitForSingleObjectEx(void*,unsigned long,int);
Lock worker_lock{{0x101}, 0};
}
namespace worker {
struct Guard {
    Lock& lock;
    explicit Guard(Lock& l) : lock(l) {
        if (enter(&lock)) raise_error(5);
        if (lock.depth == 0x7fffffff) {
            --lock.depth;
            raise_error(6);
        }
    }
    ~Guard() noexcept { leave(&lock); }
    Guard(const Guard&) = delete;
    Guard& operator=(const Guard&) = delete;
};
}
__declspec(noinline) void Service::drop_handle() {
    if (!thread_id) raise_error(1);
    if (!CloseHandle(handle)) raise_error(1);
    handle = nullptr;
    thread_id = 0;
}
__declspec(noinline) void Service::join() {
    if (!thread_id) raise_error(1);
    if (thread_id == GetCurrentThreadId()) raise_error(5);
    if (WaitForSingleObjectEx(handle, ~0ul, 0) == ~0ul || !CloseHandle(handle)) raise_error(2);
    handle = nullptr;
    thread_id = 0;
}
__declspec(noinline) void Service::detach() {
    worker::Guard guard(worker_lock);
    if (thread_id) {
        drop_handle();
    }
}
void Service::prepare() {
    worker::Guard guard(worker_lock);
    stopping = 1;
    detach();
}
void Service::finish() {
    worker::Guard guard(worker_lock);
    stopping = 1;
    if (!thread_id) return;
    join();
}

// The static runtime supplies __ltod3 (from the original Microsoft archive).
// Before CPU-feature detection the x86 library uses its portable SSE2 path.
extern "C" {
unsigned int __isa_inverted = ~0u;
__declspec(noreturn) void __fastfail(unsigned);
// Other functions in the library member share an arithmetic error handler.
// A stand-alone, no-entry measurement image cannot deliver CRT exceptions.
// Fail visibly if an unsupported arithmetic exception reaches this boundary.
__declspec(noreturn) void __cdecl _except1() {
    __fastfail(7);
}
}

// Object pool and recursive visibility, shared with the independently checked scene module.
namespace Pause {
struct Object;
struct Handle {
    u32 v;
    void f_4cb3d0();
    __forceinline void hide() const;
};
struct Link {
    Object *object;
    Link *next;
};
struct Object {
    u8 prefix[0x454];
    int interrupt;
    u8 middle[0x4b5 - 0x458];
    bool visible;
    u8 pre_id[0x4d8 - 0x4b6];
    Handle handle;
    u8 after_id[0x540 - 0x4dc];
    Link *children;
    u8 after_children[0x578 - 0x544];
    int state;
    u8 more[0x604 - 0x57c];
    unsigned action;
    u8 footer[0x644 - 0x608];
    unsigned char active;
    u8 tail[7];
    __declspec(noinline) void f_4cb420();
    __declspec(noinline) void f_4cb450();
    __forceinline void hide();
};
struct Lists {
    Link *head;
    u32 spare;
    Link *other;
    u8 rest[20];
};
struct Anm {
    u8 first[0x714];
    Lists sets[2];
    // Same handle-index domain as the historical lookup model.
    Object slots[65535];
    __declspec(noinline) Object *lookup(Handle h);
    __declspec(noinline) void f_4cb710(Object *object);
};
static_assert(sizeof(Object) == 0x64c && sizeof(Lists) == 32);
static_assert(__builtin_offsetof(Object, handle) == 0x4d8 && __builtin_offsetof(Object, children) == 0x540);
static_assert(__builtin_offsetof(Anm, slots) == 0x754);
struct Panel {
    u8 a[0x40];
    Handle left[4], right[4], center;
    Handle first[4], second[4], extra, bottom, top;
    void f_50fc90();
};
struct Scene {
    u8 a[0x5c];
    Handle left;
    u8 b[0xc8 - 0x60];
    Handle right;
    u8 c[0x310-0xcc];
    Panel* panel;
    u8 d[0x41c-0x314];
    void* bank;
};
struct Device {
    virtual void __stdcall reserved0() = 0;
    virtual void __stdcall reserved1() = 0;
    virtual void __stdcall reserved2() = 0;
    virtual void __stdcall reserved3() = 0;
    virtual void __stdcall reserved4() = 0;
    virtual void __stdcall reserved5() = 0;
    virtual void __stdcall reserved6() = 0;
    virtual void __stdcall reserved7() = 0;
    virtual void __stdcall reserved8() = 0;
    virtual int __stdcall status(unsigned *) = 0;
    virtual void __stdcall reserved10() = 0;
    virtual void __stdcall reserved11() = 0;
    virtual void __stdcall reserved12() = 0;
    virtual void __stdcall reserved13() = 0;
    virtual void __stdcall reserved14() = 0;
    virtual void __stdcall reserved15() = 0;
    virtual void __stdcall reserved16() = 0;
    virtual void __stdcall reserved17() = 0;
    virtual int __stdcall stop() = 0;
};

static_assert(__builtin_offsetof(Scene, bank)==0x41c && __builtin_offsetof(Scene, panel)==0x310);
extern "C" {
Scene* scene;
Anm* animation;
}
Object *Anm::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].other; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].active) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}

__forceinline void Object::hide() {
    bool &value = visible;
    value = false;
    for (Link *child = children; child; child = child->next)
        child->object->f_4cb420();
}
void Object::f_4cb420() { hide(); }
void Object::f_4cb450() {
    bool &value = visible;
    value = true;
    for (Link *child = children; child; child = child->next)
        child->object->f_4cb450();
}
__forceinline void Handle::hide() const {
    if (Object *o = animation->lookup(*this))
        o->hide();
}
void Anm::f_4cb710(Object *obj) {
    if (obj) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            f_4cb710(child->object);
    }
}
void Handle::f_4cb3d0() {
    Anm *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            pool->f_4cb710(child->object);
    }
    v = 0;
}
void f_416c20() {
    Scene *current = scene;
    current->left.hide();
    current->right.hide();
}
void Panel::f_50fc90() {
    for (int i = 0; i < 4; ++i) {
        left[i].hide();
        right[i].hide();
    }
    center.hide();
    for (int i = 0; i < 4; ++i) {
        first[i].hide();
        second[i].hide();
    }
    extra.hide();
    bottom.hide();
    top.hide();
}

}

// The application and session are supplied by the caller. Only the renderer-facing
// work and per-object dispatch are left to the host. No image or sound resource is loaded.
namespace Pause {
struct Frame {
    int previous, current;
    float fraction;
    unsigned slot, flags;
};
__forceinline void restart(Frame& t) {
    if (!(t.flags & 1)) {
        t.current=0;
        t.fraction=0;
        t.slot=0;
        t.flags|=1;
    }
    t.current=0;
    t.fraction=0;
    t.previous=-1;
}
struct Menu {
    u8 a[0x10];
    Frame age, secondary;
    u8 b[0x10c-0x38];
    unsigned counter;
    u8 c[0x1e8-0x110];
    Handle overlay, backdrop;
    unsigned other;
    int mode, previous, phase;
    u8 d[0x210-0x200];
    int saved_counter;
    u8 e[0x2e8-0x214];
    float saved_rate;
    u8 f[0x3f8-0x2ec];
    unsigned flags;
    void* bank;
    __declspec(noinline) void transition(int next) {
        previous=mode;
        mode=next;
        phase=0;
        restart(age);
        restart(secondary);
        counter=0;
    }
};
static_assert(sizeof(Menu)==0x400 && __builtin_offsetof(Menu,mode)==0x1f4);
struct Application {u8 a[0x1e0]; unsigned flags;};
struct Session {u8 a[0x140]; unsigned flags;};
struct Renderer {
    void (__cdecl *background)(Menu*);
    unsigned (__cdecl *create)(void* bank,unsigned script,const void* at,unsigned angle,int layer,unsigned flags,void* parent);
    void (__cdecl *interrupt)(unsigned, Object*, int);
};
extern "C" {
Menu* pause_menu;
Application* pause_app;
Renderer* pause_renderer;
float pause_rate=1.0f;
int pause_counter;
Lock notification_lock{{0x101},0};
}
// Write one bounded, zero-terminated command. Full queues discard the new request.
void enqueue(InputTools::Notice& dest,unsigned kind,int argument,const char* name) {
    worker::Guard guard(notification_lock);
    for (auto& command : dest.commands) {
        if (command.kind) continue;
        command.kind=kind;
        command.parameter=argument;
        unsigned i=0;
        while (name[i] && i<sizeof(command.name)-1) {
            command.name[i]=name[i];
            ++i;
        }
        command.name[i]=0;
        command.progress=0;
        return;
    }
}
void silence(InputTools::Notice& dest) {
    dest.requests[0].id=-1;
    for (auto& status : dest.state) {
        status.was_playing=0;
        if (auto* device=static_cast<Device*>(status.buffer)) {
            unsigned previous=0;
            device->status(&previous);
            status.was_playing=previous&1;
            device->stop();
        }
    }
}
void send(Object* target,int code) {
    if (target->action) pause_renderer->interrupt(target->action,target,code);
    target->interrupt=code;
}
void signal(Handle h,int message) {
    auto* obj=animation->lookup(h);
    if (!obj) return;
    send(obj,message);
    for (Link* link=obj->children;link;link=link->next) send(link->object,message);
}
void enter_pause() {
    Menu* menu=pause_menu;
    if (!pause_app || (pause_app->flags & 2u)) return;
    auto* session=static_cast<Session*>(InputTools::in_session);
    // Stand-alone callers can be outside an active match. The original caller supplies all of these.
    if (!session || !menu || !scene || !animation || !pause_renderer ||
        !pause_renderer->background || !pause_renderer->create || !pause_renderer->interrupt) return;
    menu->transition(1);
    menu->phase=1;
    restart(menu->age);
    session->flags|=16;
    pause_renderer->background(menu);
    menu->bank=scene->bank;
    menu->overlay.f_4cb3d0();
    menu->overlay.v=pause_renderer->create(menu->bank,0x58,nullptr,0,-1,4,nullptr);
    signal(menu->overlay,3);
    silence(InputTools::notice);
    enqueue(InputTools::notice,6,0,"Pause");
    menu->saved_rate=pause_rate;
    pause_rate=1.0f;
    menu->saved_counter=pause_counter;
    pause_counter=0;
    if (scene->panel) scene->panel->f_50fc90();
    f_416c20();
    menu->flags|=4;
    pause_app->flags|=2;
}
}
namespace InputTools {
extern "C" void __cdecl end_stream() { Pause::enter_pause(); }
}
