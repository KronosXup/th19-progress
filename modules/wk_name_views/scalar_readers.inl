#include "value.h"
namespace script {
int Value::read_integer() {
    f_439e60();
    auto depth = f_439e50();
    auto type = f_439e70();
    auto p = static_cast<int *>(f_439e10());
    if (type == 'i' && !depth)
        return *p;
    return 0;
}
unsigned char Value::read_octet() {
    f_439e60();
    auto depth = f_439e50();
    auto type = f_439e70();
    auto p = static_cast<unsigned char *>(f_439e10());
    if (type == 'o' && !depth)
        return *p;
    return 0;
}
} // namespace script
