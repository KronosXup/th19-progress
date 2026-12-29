// The device layer, configuration UI and recording callbacks use the same input objects.
#include <algorithm>
namespace InputTools {
extern "C" {
extern signed char typing[256], previous_keys[256], differences[256], repeats[256];
extern u8 direct_keys[256];
extern int mode_index, mode_option;
extern void* in_session;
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
extern "C" Notice notice;

// Query sites A and B have separate retail addresses, with identical code.
// A binding set uses the matched bits or a neutral fallback. Keeping this
// selection explicit reproduces both paired tests in MSVC.
// Paired queries return a boolean. The ordinary query returns the matching bits.
struct Buttons {
    u32 bits;
    u32 value_or(u32 fallback) const {
        return bits ? bits : fallback;
    }
};
__forceinline Buttons edge(Input* p, u32 mask) {
    if (p) {
        return Buttons{p->pressed & mask};
    }
    return Buttons{0};
}

__forceinline int pulse(Input* p, u32 m) {
    if (p) {
        return (p->pressed & m) || (p->mask_a & m);
    }
    return 0;
}
__forceinline u32 query_edge(u32 mask) {
    if (pair) {
        return edge(input_view[0], mask).value_or(0) || edge(input_view[1], mask).value_or(0);
    }
    return edge(input_view[2], mask).value_or(0);
}
__forceinline int query_repeat(u32 mask) {
    if (pair) {
        return pulse(input_view[0], mask) || pulse(input_view[1], mask);
    }
    return pulse(input_view[2], mask);
}
unsigned __fastcall edgeA(void*, u32 mask) {
    return query_edge(mask);
}
int __fastcall repeatA(void*, u32 mask) {
    return query_repeat(mask);
}
unsigned __fastcall edgeB(void*, u32 mask) {
    return query_edge(mask);
}
int __fastcall repeatB(void*, u32 mask) {
    return query_repeat(mask);
}
// This polling path asks DirectInput for its keyboard. The text entry path
// copies the first keyboard slot under the input lock instead.
int readKeyboard() {
    memset(direct_keys, 0, sizeof(direct_keys));
    if (is_active) {
        int status = manager->keyboard->getState(256, direct_keys);
        if (status == int(0x8007001eu) || status) {
            manager->keyboard->acquire();
        }
        return 1;
    }
    return 0;
}
__forceinline int capture() {
    memset(typing, 0, sizeof(typing));
    if (is_active) {
        Hold l(input_lock);
        memcpy(typing, manager->slots[0].key, sizeof(typing));
    }
    return 0;
}
struct TextEntry {
    unsigned char unused[0x11f8];
    int ready;
    void repeatKeyboard();
};
void TextEntry::repeatKeyboard() {
    memcpy(previous_keys, typing, sizeof(typing));
    capture();
    for (int i = 0; i < 256; i++) {
        differences[i] = (typing[i] ^ previous_keys[i]) & 128;
        if (typing[i] >= 0) {
            repeats[i] = 0;
        } else {
            if (++repeats[i] >= 24) {
                differences[i] = static_cast<signed char>(128);
                repeats[i] = 15;
            }
        }
    }
    ready = 1;
}
// Mode and submode each have their own bounds. Only the paired local mode
// needs to resolve conflicting keyboard assignments.
struct SessionSide : Pair {
    u8 spare[0x11fc - sizeof(Pair)];
    int side;
};
void arrange() {
    mode_index = std::clamp(mode_index, 0, 3);
    switch (mode_index) {
    case 0:
    case 1:
        manager->playerOrder[0] = 2;
        manager->playerOrder[1] = 1;
        break;
    case 2: {
        manager->playerOrder[0] = 0;
        manager->playerOrder[1] = 1;
        mode_option = std::clamp(mode_option, 0, 4);
        switch (mode_option) {
        case 0: {
            if ((manager->selection[0] == 0 &&
                 (manager->selection[1] == 0 || manager->selection[1] == 1 ||
                  manager->selection[1] == 2)) ||
                (manager->selection[1] == 0 &&
                 (manager->selection[0] == 0 || manager->selection[0] == 1 ||
                  manager->selection[0] == 2))) {
                manager->selection[0] = 1;
                manager->selection[1] = 2;
            }
            if (manager->selection[0] == manager->selection[1]) {
                if (manager->selection[0] == 1 || manager->selection[0] == 2) {
                    manager->selection[0] = 1;
                    manager->selection[1] = 2;
                } else {
                    manager->selection[1] = 0;
                }
            }
            break;
        }
        case 3: {
            // Both sides write the same player order in this build.
            if (static_cast<SessionSide*>(pair)->side == 0) {
                manager->playerOrder[0] = 0;
                manager->playerOrder[1] = 1;
            } else {
                manager->playerOrder[0] = 0;
                manager->playerOrder[1] = 1;
            }
        }
        }
        break;
    }
    }
}
void __fastcall copyBindings(Bindings* dst, const Bindings* src) {
    for (int i = 0; i < 9; i++) {
        dst->key[i] = src->key[i];
    }
}
// The edit table holds sixteen slots per profile. Only the first five or
// nine participate, depending on the active device.
struct KeyEditor {
    u8 initial[0xec];
    i16 direct[16], pad[16], keys[16];
    u8 middle[0x1c0 - 0x14c];
    struct Pulse {
        int action, time;
        float duration;
        int remainder, flags;
        __forceinline void activate() {
            if (!(flags & 1)) {
                time = 0;
                duration = 0;
                remainder = 0;
                flags |= 1;
            }
            time = 8;
            duration = 8;
            action = 7;
        }
    } timer;
    int reserved[4];
    int player;
    __forceinline int type() {
        return manager->slots[manager->selection[player]].type;
    }
    __forceinline int nkeys() {
        return type() == 0 || type() == 4 || type() == 3 ? 9 : 5;
    }
    void bind(int index, int key);
};
void KeyEditor::bind(int index, int key) {
    auto group = type();
    i16* table = group == 1 ? direct : group == 2 ? pad : keys;
    if (table[index] == key) {
        return;
    }
    for (int i = 0; i < nkeys(); i++) {
        if (i != index && table[i] == key) {
            table[i] = table[index];
        }
    }
    table[index] = short(key);
    notice.press(7, 0);
    timer.activate();
}
static_assert(__builtin_offsetof(KeyEditor, player) == 0x1e4);

// Secondary input history. The counter path tracks one repeat period.
enum Secondary { Base, Current, Previous, Repeat, Pressed, Released };
__forceinline void countLow(Input* p) {
    unsigned bits = p->more[Current];
    p->more[Repeat] = 0;
    p->tail[0] = 0;
    unsigned flag = 1;
    for (int i = 0; i < 32; i++, flag <<= 1, bits >>= 1) {
        if (bits & 1) {
            p->low_repeat[i]++;
            p->low_held[i]++;
            if (p->low_repeat[i] >= 8) {
                p->tail[0] |= flag;
            }
            if (p->low_repeat[i] >= 26) {
                p->more[Repeat] |= flag;
                p->low_repeat[i] -= 8;
            }
        } else {
            p->low_repeat[i] = 0;
            p->low_held[i] = 0;
        }
    }
    p->more[Pressed] = (p->more[Previous] ^ p->more[Current]) & p->more[Current];
    p->more[Released] = (p->more[Previous] ^ p->more[Current]) & ~p->more[Current];
}
__declspec(noinline) void __fastcall updateLow(Input* p) {
    countLow(p);
}
struct TrackInfo {
    unsigned unused[2];
    int frames;
};
// A track keeps a stream of three 16-bit values per frame and a slower
// byte stream. Slot zero is the inactive track (index -1).
struct Track {
    u16* input;
    int skip;
    u8* marker;
    TrackInfo* info;
    int pos;
    int rest[5];
};
static_assert(sizeof(Track) == 40);
struct Clip {
    u8 start[0x90];
    Track slots[8];
    u8 flag;
    u8 pad[3];
    int frame, extra, index, flags;
    __forceinline Track& active() {
        return (slots + 1)[index];
    }
    __forceinline int record();
    int play();
};
static_assert(__builtin_offsetof(Clip, frame) == 0x1d4);
__declspec(dllexport) int __cdecl recordCallback(Clip* c) {
    return c->record();
}
__declspec(dllexport) int __cdecl playCallback(Clip* c) {
    return c->play();
}

__forceinline int Clip::record() {
    if (in_session) {
        for (int i = 0; i < 4; i++) {
            auto last = device_input[i].more[Current];
            device_input[i].more[Current] = device_input[i].raw & 65535;
            device_input[i].more[Previous] = last;
            countLow(&device_input[i]);
        }
        if (pair) {
            pair->players[0].more[Previous] = pair->players[0].more[Current];
            pair->players[0].more[Current] = pair->players[0].raw & 65535;
            updateLow(&pair->players[0]);
            pair->players[1].more[Previous] = pair->players[1].more[Current];
            pair->players[1].more[Current] = pair->players[1].raw & 65535;
            updateLow(&pair->players[1]);
        }
        if (frame >= 0) {
            frame++;
        }
    }
    return 1;
}
__forceinline void clearLow() {
    device_input->more[Current] = 0;
    device_input->more[Pressed] = 0;
    device_input->more[Released] = 0;
}
// The three all-ones words end the stream. For other records the counter
// recomputes the two edge masks from the previous and current commands.
int Clip::play() {
    if (in_session && !(flags & 2)) {
        if (active().pos < 0) {
            clearLow();
            return 1;
        }
        if (index >= 0) {
            device_input->more[Previous] = device_input->more[Current];
            if (active().pos < active().info->frames) {
                if (active().input[0] == 65535 && active().input[1] == 65535 &&
                    active().input[2] == 65535) {
                    clearLow();
                    end_stream();
                    index = -1;
                    return 1;
                }
                device_input->more[Current] = active().input[0];
                device_input->more[Pressed] = active().input[1];
                device_input->more[Released] = active().input[2];
                updateLow(device_input);
                flag = *active().marker;
                active().input += 3;
                if (frame % 30 == 0) {
                    active().marker++;
                }
            } else {
                clearLow();
            }
            active().pos++;
        } else {
            clearLow();
        }
        frame++;
    }
    return 1;
}
} // namespace InputTools
