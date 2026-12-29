// Local comparison client. Implementation and header are mounted unmodified from the user's existing source.
#include "recovered/core/rng.cpp"
extern "C" {
__declspec(dllexport) unsigned portable_bounded(th19::Rng *state, unsigned limit) {
    return th19::Rng_Range(state,limit);
}
__declspec(dllexport) unsigned portable_raw(th19::Rng *state) {
    return th19::Rng_Next(state);
}
__declspec(dllexport) void portable_symmetric(th19::Rng *state, float width, float *out) {
    *out=th19::Rng_RandomSymmetric(state,width);
}
__declspec(dllexport) void portable_scaled(th19::Rng *state, float width, float *out) {
    *out=th19::Rng_RandomScaled(state,width);
}
}
