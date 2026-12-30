#include "tagged807.h"
namespace tagged807 {
void Value::f_43a3e0(const void *p, unsigned char t, unsigned char k, unsigned count,
                     unsigned char copy) {
    release_storage(nullptr, 0);
    initialize(p, t, k, 1, &count, copy);
}
void Value::f_43a410(const void *p, unsigned char t, unsigned char k, unsigned rank,
                     const unsigned *extents, unsigned char copy) {
    release_storage(nullptr, 0);
    initialize(p, t, k, rank, extents, copy);
}
void Value::f_43a440(const void *p, unsigned char t, unsigned char k, unsigned char copy) {
    unsigned count = 1;
    release_storage(nullptr, 0);
    initialize(p, t, k, 0, &count, copy);
}
void Value::f_43a640() { initialize(nullptr, 0x2a, 0, 0, nullptr, 0); }
void Value::f_43a660(unsigned char t) { tag = t; }
} // namespace tagged807
