
using i64 = long long;
extern "C" {
extern Lock timer_lock;
extern i64 counter_frequency;
extern unsigned long long counter_start;
extern double time_base;
__declspec(dllimport) int __stdcall QueryPerformanceCounter(i64*) noexcept;
__declspec(dllimport) unsigned long __stdcall timeGetTime() noexcept;
}
namespace FrameClock {
__declspec(dllexport) double __vectorcall f_4b5920() {
    acquire(timer_lock);
    double elapsed;
    if (counter_frequency) {
        i64 now;
        QueryPerformanceCounter(&now);
        elapsed = static_cast<double>(
                      static_cast<i64>(static_cast<unsigned long long>(now) - counter_start)) /
                  static_cast<double>(counter_frequency);
        if (time_base > elapsed) {
            time_base = elapsed;
        }
        elapsed -= time_base;
    } else {
        elapsed = static_cast<double>(timeGetTime());
        if (time_base > elapsed) {
            time_base = elapsed;
        }
        // Keep the observed conversion order, including the fallback baseline units.
        elapsed = (elapsed - time_base * 1000.0) / 1000.0;
    }
    leave(&timer_lock);
    return elapsed;
}
} // namespace FrameClock
