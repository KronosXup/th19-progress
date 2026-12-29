// Reconstructed from TH19 v1.10c (th19.exe, MSVC 14.40).
// Original addresses:
//   Rng struct layout       : 0x18 bytes (globals at 0x5c65f0, 0x5c6608, 0x5c6620, 0x5c6638)
//   Rng_Next (0x402540)     : seed = seed * 0xbc8f % 0x7fffffff; last = seed; return seed % range
//   Rng_Range (0x402630)    : return n != 0 ? Rng_Next(this) % n : 0
//   Rng_Angle (0x4042b0)    : float angle in [-pi, pi) derived from Rng_Next(this)
// Initialisation seen in FUN_00533c30:
//   last = timeGetTime(); range = 0xffff00; seed = last % 0x7fffffff; if (seed == 0) seed = 1;
#pragma once

#include <cstddef>
#include <cstdint>

namespace th19 {

struct Rng {
    uint32_t field_00;  // +0x00 (unused by reconstructed routines)
    uint32_t seed;      // +0x04
    uint32_t field_08;  // +0x08
    uint32_t field_0c;  // +0x0c
    uint32_t range;     // +0x10 (return modulus; default 0xffff00)
    uint32_t last;      // +0x14 (copy of raw seed after last step)
};
// The relay's rand_seed1..4 are +4 and +0x14 of the last two globals.
static_assert(offsetof(Rng, seed) == 4 && offsetof(Rng, last) == 0x14);
static_assert(sizeof(Rng) == 0x18, "Rng must match the original 0x18-byte layout");

// 0x402540: advances the LCG and returns (raw_seed % range).
uint32_t Rng_Next(Rng* self);

// 0x402630: returns 0 when n == 0, otherwise Rng_Next(self) % n.
uint32_t Rng_Range(Rng* self, uint32_t n);

// 0x4042b0: advances the LCG and maps the result into a float angle.
float Rng_Angle(Rng* self);

// 0x404c40: advances the LCG and returns value / (range - 1) as float in [0,1].
float Rng_Random01(Rng* self);

// 0x404bd0: symmetric random float in [-half_range, half_range]:
//   ((value / (range / 2 - 1)) - 1) * half_range
float Rng_RandomSymmetric(Rng* self, float half_range);

// 0x404b70: random float in [-1, 1] without multiplying by a scale.
float Rng_RandomSymmetric1(Rng* self);

// 0x404c90: scaled random float: (value / (range - 1)) * max_value
float Rng_RandomScaled(Rng* self, float max_value);

// Reconstructed initialisation from FUN_00533c30 (time value passed in).
void Rng_SeedFromTime(Rng* self, uint32_t time_ms);

}  // namespace th19
