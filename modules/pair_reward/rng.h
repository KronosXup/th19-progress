struct Rng {
    u32 reserved, seed, unknown1, unknown2, range, last;
    u32 advance() noexcept {
        const unsigned long long product = static_cast<unsigned long long>(seed) * 0xbc8fu;
        seed = static_cast<u32>(product % 0x7fffffffu);
        return seed;
    }
    __forceinline void initialize(unsigned input) {
        unsigned v = input % 0x7fffffff;
        last = input;
        unknown1 = 0;
        unknown2 = 0xffff00;
        range = 0xffff00;
        if (v == 0)
            v = 1;
        seed = v;
    }
    u32 next();
    __forceinline float angle() {
        const float pi = 3.1415927410125732f;
        return (float(next()) / (float(range) / 2.f - 1.f) - 1.f) * pi;
    }
    __declspec(dllexport) u32 bounded(u32 n);
    float symmetric(float);
    float scaled(float);
};
extern "C" {
extern Rng first_rng, second_rng, rng1, rng4;
extern unsigned round_options[3];
}
