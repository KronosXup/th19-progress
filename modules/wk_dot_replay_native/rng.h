struct Rng {
    u32 reserved, seed, unknown1, unknown2, range, last;
    u32 advance() noexcept {
        const unsigned long long product = static_cast<unsigned long long>(seed) * 0xbc8fu;
        seed = static_cast<u32>(product % 0x7fffffffu);
        return seed;
    }
    u32 next();
    __declspec(noinline) float unit();
    __forceinline float delta(float r) { return (float(next()) / (float(range) / 2.f - 1.f) - 1.f) * r; }
    __declspec(dllexport) __declspec(noinline) unsigned short support_401960();
    __forceinline float angle() {
        const float pi = 3.1415927410125732f;
        return (float(next()) / (float(range) / 2.f - 1.f) - 1.f) * pi;
    }
    __declspec(dllexport) u32 bounded(u32 n);
    float symmetric(float);
    float scaled(float);
};
extern "C" {
extern Rng rng1, rng4;
}
