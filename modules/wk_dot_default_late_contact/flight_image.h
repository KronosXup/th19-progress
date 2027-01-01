#pragma once
extern "C" void __cdecl release(void*) noexcept;
struct FlightImage final : Object {
    void release_owned();
    void shutdown() noexcept {release_owned();}
    ~FlightImage() noexcept { shutdown(); }
};
