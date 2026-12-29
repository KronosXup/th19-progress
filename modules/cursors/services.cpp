#include "state.h"
#include "checks.h"
extern "C" {
int _fltused;
const Matrix identity = {{{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
__declspec(dllexport) const Record *template_at(const Scripts *records, unsigned index) {
    return records->originals + index;
}
}
