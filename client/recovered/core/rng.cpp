#include "recovered/core/rng.h"

namespace th19 {

namespace {
constexpr uint32_t kMul = 0xbc8f;
constexpr uint32_t kMod = 0x7fffffffu;
constexpr float kPi = 3.1415927410125732f;  // 0x40490fdb at 0x5aa2bc
}  // namespace

uint32_t Rng_Next(Rng* self) {
    const uint64_t product = static_cast<uint64_t>(self->seed) * kMul;
    const uint32_t next = static_cast<uint32_t>(product % kMod);
    self->seed = next;
    self->last = next;
    return next % self->range;
}

uint32_t Rng_Range(Rng* self, uint32_t n) {
    if (n == 0) {
        return 0;
    }
    return Rng_Next(self) % n;
}

float Rng_Angle(Rng* self) {
    // Original uses cvtdq2pd -> addsd (unsigned conversion) -> cvtpd2ps.
    // u32 -> f64 is exact and f64 -> f32 rounds once, identical to (float)u32.
    const float value = static_cast<float>(Rng_Next(self));
    const float range = static_cast<float>(self->range);
    const float denom = range / 2.0f - 1.0f;
    return (value / denom - 1.0f) * kPi;
}

float Rng_Random01(Rng* self) {
    // 0x404c40
    const float value = static_cast<float>(Rng_Next(self));
    const float range = static_cast<float>(self->range);
    return value / (range - 1.0f);
}

float Rng_RandomSymmetric(Rng* self, float half_range) {
    // 0x404bd0
    const float value = static_cast<float>(Rng_Next(self));
    const float range = static_cast<float>(self->range);
    const float denom = range / 2.0f - 1.0f;
    return (value / denom - 1.0f) * half_range;
}

float Rng_RandomSymmetric1(Rng* self) {
    // 0x404b70
    const float value = static_cast<float>(Rng_Next(self));
    const float range = static_cast<float>(self->range);
    const float denom = range / 2.0f - 1.0f;
    return value / denom - 1.0f;
}

float Rng_RandomScaled(Rng* self, float max_value) {
    // 0x404c90
    const float value = static_cast<float>(Rng_Next(self));
    const float range = static_cast<float>(self->range);
    return value / (range - 1.0f) * max_value;
}

void Rng_SeedFromTime(Rng* self, uint32_t time_ms) {
    self->last = time_ms;
    self->range = 0x00ffff00u;
    self->seed = time_ms % kMod;
    if (self->seed == 0) {
        self->seed = 1;
    }
}

}  // namespace th19
