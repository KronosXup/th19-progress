struct Rng {
    u32 reserved, seed;
    u32 unknown1, unknown2;
    u32 range;
    u32 last; // Full draw, before taking a remainder or selecting the low bits.

    // Advance the Park-Miller generator exactly once. The caller owns the stream lock.
    u32 advance() noexcept {
        const unsigned long long product = static_cast<unsigned long long>(seed) * 48271u;
        seed = static_cast<u32>(product % 0x7fffffffu);
        return seed;
    }

  private:
    inline u32 draw() noexcept;

  public:
    template <u32 count> inline u32 choose();
    u32 next();
    // The two trajectory timers consume the low 16 bits of a fresh draw.
    __declspec(dllexport) unsigned short support_401960();
    __declspec(noinline) float unit();
    inline u32 operator()() { return next(); }
    inline float angle() {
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
