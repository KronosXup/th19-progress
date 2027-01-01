#include "vars.h"
#include "arena.h"
#include "lock_ops.h"
extern "C" void *__cdecl clear_bytes(void *,int,unsigned);
#include "notice_owner.h"
#include "network_owner.h"
NetworkInf::NetworkInf() = default;

void NetworkInf::receivePacket(void *packet) {receive_packets.push_back(packet);}
void NetworkInf::releaseReceived() {
    auto &packets=receive_packets;
    while(!packets.empty()) {
        auto *packet=packets.front();
        const auto first=packets.begin();
        packets.erase(first);
        if(packet) {
            std::lock_guard<Lock> lock(allocation_guard);
            ::operator delete(packet);
        }
    }
}

void QueuePair::prime() {
        for (int i = 0; i < 10; ++i) {
            buffer[0][i].flags = 0;
            buffer[1][i].flags = 0;
            buffer[0][i].keys = 0;
            buffer[1][i].keys = 0;
        }
        count[0] = delay;
        count[1] = delay;
        enabled = 1;
    }
void NetworkInf::resetPair() {
    queues.prime();
    history.write = 0;
    wait = 0;
    status = 0;
    remote = 0;
    sequence = 0;
    b = 0;
    a = 0;
    state_0618 = 0;
    state_061c = 0;
    input_state = 0;
    local_side = 0;
    history.frame[0] = -1;
    history.value[0] = 0;
    history.frame[1] = -1;
    history.value[1] = 0;
    history.frame[2] = -1;
    history.value[2] = 0;
    history.frame[3] = -1;
    history.value[3] = 0;
    history.frame[4] = -1;
    history.value[4] = 0;
    history.frame[5] = -1;
    history.value[5] = 0;
    history.frame[6] = -1;
    history.value[6] = 0;
    history.frame[7] = -1;
    history.value[7] = 0;

    pending = 0;
    frame = 0;
    std::memset(&local_input, 0, sizeof(Input));
    std::memset(&remote_input, 0, sizeof(Input));
    remaining = 0;
    interval = 120;
    next_input = -1;
}
void NetworkInf::restartPair() {
    std::memset(&live,0,sizeof(live));
    std::memset(&empty[0],0,sizeof(empty[0]));
    std::memset(&empty[1],0,sizeof(empty[1]));
    releaseReceived();
    flags &= ~0x463cu;
    resetPair();
}

