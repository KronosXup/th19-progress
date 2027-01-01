#pragma once
// Only the fields required by the byte-verified request routines are known.
// This view does not construct or emulate the full Photon client, its
// vtables, or the external transport. Original 4456C0 constructs the actual
// ExitGames::LoadBalancing::Client at NetworkLogicInf+0x10.
struct PhotonClientStateView {
    unsigned char before_state[0x158];
    int client_state;
    __declspec(dllexport) bool joined() const;
};
static_assert(offsetof(PhotonClientStateView,client_state)==0x158);
struct NetworkLogicView {
    unsigned char owner[0x10];
    PhotonClientStateView client;
};
static_assert(offsetof(NetworkLogicView,client)==0x10);
