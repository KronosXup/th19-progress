// MSVC requires this data symbol when a freestanding integer-only module is linked
// with the separate floating point comparison client. No game source references it.
extern "C" {
int _fltused;
}
