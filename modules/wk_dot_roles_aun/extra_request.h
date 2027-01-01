#pragma once
struct ExSpawnArgs {
    Vec source;
    Vec destination, tangent_a, tangent_b;
    int attribute, code, policy;
    int side;
    int mode, variant, mark, override_tangents, settled;
    // Every path starts empty, including the middle route's Y coordinate.
    inline void prepare_choice() {
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto length = __builtin_offsetof(ExSpawnArgs, attribute);
        constexpr auto block = 4 * sizeof(float);
        static_assert(length == 3 * block);
        memset(storage, 0, 2 * block);
        memset(storage + 2 * block, 0, block);
        attribute = 0;
        code = 0;
        policy = 0;
        constexpr auto modes = __builtin_offsetof(ExSpawnArgs, mode);
        memset(storage + modes, 0, __builtin_offsetof(ExSpawnArgs, settled) - modes);
        settled = 0;
    }
    // Zero trajectory depth, tangents and attributes together. The producer
    // fills source, destination XY and side before dispatching the request.
    inline void prepare_trajectory() {
        source.x = 0.f;
        source.y = 0.f;
        source.z = 0.f;
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto depth = __builtin_offsetof(ExSpawnArgs, destination) + __builtin_offsetof(Vec, z);
        memset(storage + depth, 0, __builtin_offsetof(ExSpawnArgs, code) - depth);
        code = 0;
        policy = 0;
    }
    // Aimed requests replace all three coordinates, including depth.
    inline void prepare_aimed_wave() {
        source.x = 0.f;
        source.y = 0.f;
        source.z = 0.f;
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto tangents = __builtin_offsetof(ExSpawnArgs, tangent_a);
        memset(storage + tangents, 0, __builtin_offsetof(ExSpawnArgs, policy) - tangents);
        policy = 0;
        settled = 0;
        constexpr auto modes = __builtin_offsetof(ExSpawnArgs, mode);
        memset(storage + modes, 0, __builtin_offsetof(ExSpawnArgs, settled) - modes);
    }
    inline void prepare_wave() {
        prepare_trajectory();
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto modes = __builtin_offsetof(ExSpawnArgs, mode);
        memset(storage + modes, 0, __builtin_offsetof(ExSpawnArgs, settled) - modes);
        settled = 0;
    }
};
struct FlightSettings : ExSpawnArgs { FlightSettings() noexcept; };
