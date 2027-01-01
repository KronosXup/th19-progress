#pragma once
#include "network_input.h"
#include "thread_owner.h"
#include <deque>
#include <memory_resource>
#include <cstring>
#include "pair_records.h"

struct NetworkSelection : NoticeSelection {
    NetworkSelection() { support_40a700(); }
};

template<unsigned N> struct NetworkText {
    char bytes[N];
    NetworkText() {std::memset(bytes,0,N);}
};
struct NetworkPosition : Vec {
    NetworkPosition() {x=0;y=0;z=0;}
};
// Construction investigation. The original complete network teardown and
// external network lifecycle are separate, unresolved methods.
class NetworkInf : public TaskInf {
public:
    Bank* bank=nullptr;
    Handle handles[5]{};
    unsigned phase=0;
    unsigned state_002c=0;
    unsigned phase_frames=0;
    unsigned state_0034=0;
    int status=0;
    int pending=0;
    int frame=0;
    int last=0;
    int wait=0;
    int remote=0;
    unsigned sequence=0;
    unsigned a=0;
    unsigned b=0;
    unsigned state_005c=0;
    unsigned state_0060=0;
    unsigned state_0064=0;
    int blocked=0;
    int timeout=0;
    unsigned flags=0;
    unsigned countdown=0;
    unsigned state_0078=0;
    unsigned state_007c=0;
    unsigned state_0080=0;
    unsigned state_0084=0;
    int input_state=0;
    int local_side=0;
    unsigned state_0090=0;
    unsigned interval=0;
    Input local_input, remote_input;
    unsigned state_0618=0;
    unsigned state_061c=0;
    NetworkText<256> address, address_copy, address_peer, address_auxiliary;
    NetworkText<1024> message;
    bool connected=false;
    unsigned mode=1;
    unsigned state_0e28=0;
    unsigned state_0e2c=0;
    ThreadOwner reader{};
    unsigned state_0e3c=0;
    unsigned state_0e40=0;
    unsigned state_0e44=0;
    JoinedInput live{};
    FrameInput alternate;
    JoinedInput previous{};
    FrameInput pending_inputs[4];
    int remaining=0;
    ThreadOwner writer{};
    std::pmr::deque<void*> receive_packets;
    JoinedInput empty[2]{};
    unsigned state_0eec=0;
    unsigned state_0ef0=0;
    unsigned state_0ef4=0;
    unsigned state_0ef8=0;
    unsigned state_0efc=0;
    unsigned state_0f00=0;
    unsigned state_0f04=0;
    unsigned state_0f08=0;
    unsigned state_0f0c=0;
    int next_input=0;
    unsigned state_0f14=0;
    unsigned state_0f18=0;
    FrameTask *network_update=nullptr,*network_draw=nullptr,*network_auxiliary=nullptr;
    std::pmr::deque<int> send_commands;
    QueuePair queues;
    History history;
    NetworkSelection selection;
    unsigned selection_status=0;
    NetworkText<128> name;
    unsigned state_11f8=0;
    unsigned side=0;
    void *configuration=nullptr;

    __declspec(dllexport) NetworkInf();
    ~NetworkInf() noexcept override = default;
    __declspec(dllexport) void releaseReceived();
    __declspec(dllexport) void receivePacket(void *packet);
    __declspec(dllexport) void resetPair();
    __declspec(dllexport) void restartPair();
    void activate() override {update->flags|=2;draw->flags|=2;}
};
static_assert(sizeof(NetworkInf)==0x1204);
static_assert(__builtin_offsetof(NetworkInf,handles)==0x14 &&
    __builtin_offsetof(NetworkInf,local_input)==0x98 &&
    __builtin_offsetof(NetworkInf,remote_input)==0x358 &&
    __builtin_offsetof(NetworkInf,address)==0x620 &&
    __builtin_offsetof(NetworkInf,connected)==0xe20 &&
    __builtin_offsetof(NetworkInf,reader)==0xe30 &&
    __builtin_offsetof(NetworkInf,writer)==0xea8 &&
    __builtin_offsetof(NetworkInf,receive_packets)==0xeb4 &&
    __builtin_offsetof(NetworkInf,network_update)==0xf1c &&
    __builtin_offsetof(NetworkInf,send_commands)==0xf28 &&
    __builtin_offsetof(NetworkInf,live)==0xe48 &&
    __builtin_offsetof(NetworkInf,queues)==0xf40 &&
    __builtin_offsetof(NetworkInf,history)==0x1058 &&
    __builtin_offsetof(NetworkInf,selection)==0x109c &&
    __builtin_offsetof(NetworkInf,configuration)==0x1200);
