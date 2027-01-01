#pragma once
struct NetworkInputRecord {
    unsigned magic,version,bytes;
    char shortName[10];u8 beforePlayer[0x60-0x16];
    char playerName[34],profileName[34];
    u8 trophies[0x88];
    u8 primaryAbilities[40];u8 beforeSelection[0x1ac-0x154];
    unsigned short selection;
    u8 reservedSelection[0x1ee-0x1ae];
    u8 secondaryAbilities[40];u8 beforeOptions[0x26e-0x216];
    u8 firstOptions[32],secondOptions[32];u8 reservedOptions[32];u8 optionState;
    u8 pre[32],after_payload,checksum,post[32];u8 reservedLast[7];
    u8* data() {return trophies;}
    const u8* data() const {return trophies;}
    __declspec(dllexport) u8 network_checksum() const;
    __forceinline void refresh();
    __declspec(dllexport) void initialize();
};
struct NetworkWorld {
    u8 head[0x2e868];
    NetworkInputRecord record;
    u8 before_queue[0x5d700-0x2e868-sizeof(NetworkInputRecord)];
    unsigned queue_size;
    unsigned queue[256];
};
static_assert(sizeof(NetworkInputRecord)==0x318 && __builtin_offsetof(NetworkInputRecord,trophies)==0xa4 && __builtin_offsetof(NetworkInputRecord,primaryAbilities)==0x12c && __builtin_offsetof(NetworkInputRecord,selection)==0x1ac && __builtin_offsetof(NetworkInputRecord,secondaryAbilities)==0x1ee && __builtin_offsetof(NetworkInputRecord,firstOptions)==0x26e && __builtin_offsetof(NetworkInputRecord,secondOptions)==0x28e && __builtin_offsetof(NetworkInputRecord,optionState)==0x2ce && __builtin_offsetof(NetworkInputRecord,pre)==0x2cf && __builtin_offsetof(NetworkInputRecord,checksum)==0x2f0 && __builtin_offsetof(NetworkInputRecord,post)==0x2f1);
static_assert(__builtin_offsetof(NetworkWorld,record)==0x2e868 && __builtin_offsetof(NetworkWorld,queue_size)==0x5d700 && __builtin_offsetof(NetworkWorld,queue)==0x5d704);
extern "C" NetworkWorld *network_world;
