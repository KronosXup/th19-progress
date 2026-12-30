#include "tagged807.h"
namespace tagged807 {
int Value::f_449100() {
    extents();
    auto depth = dimensions();
    auto type = kind();
    auto p = static_cast<int *>(address());
    if (type == 'i' && !depth)
        return *p;
    return 0;
}
unsigned char Value::f_449270() {
    extents();
    auto depth = dimensions();
    auto type = kind();
    auto p = static_cast<unsigned char *>(address());
    if (type == 'o' && !depth)
        return *p;
    return 0;
}
} // namespace tagged807
