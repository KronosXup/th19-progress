#pragma once
struct NetworkInputRecord {
    u8 prefix[0xa4];
    u8 payload[0x24b];
    u8 after_payload, checksum;
    u8 post[32];
    __declspec(dllexport) u8 network_checksum() const;
    __forceinline void refresh();
};
struct NetworkWorld {
    u8 head[0x2e868];
    NetworkInputRecord record;
    u8 before_queue[0x5d700-0x2e868-sizeof(NetworkInputRecord)];
    unsigned queue_size;
    unsigned queue[256];
    __declspec(dllexport) void f_408080();
    __declspec(dllexport) void f_4132c0(unsigned index,unsigned);
};
static_assert(__builtin_offsetof(NetworkInputRecord,checksum)==0x2f0 && __builtin_offsetof(NetworkInputRecord,post)==0x2f1);
static_assert(__builtin_offsetof(NetworkWorld,record)==0x2e868 && __builtin_offsetof(NetworkWorld,queue_size)==0x5d700 && __builtin_offsetof(NetworkWorld,queue)==0x5d704);
extern "C" NetworkWorld *network_world;
