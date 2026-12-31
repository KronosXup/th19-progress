#pragma once
// Returning a reference retains the behavior of <algorithm> for the duration of the full expression.
// No exception runtime or operating system service is needed for integer bounds.
namespace bounds {
inline const int &clamp(const int &x, const int &low, const int &high) {
    const int &lower = x < low ? low : x;
    return x > high ? high : lower;
}
} // namespace bounds
