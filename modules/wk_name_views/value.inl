#include "value.h"
namespace script {
unsigned char Value::f_439e00() const {
    if (tag == 'c')
        return subtag;
    return 0;
}
void *Value::f_439e10() {
    void *p = data;
    if (!p && tag != '*' && !rank)
        p = inline_value;
    return p;
}
void *Value::f_439e30() {
    void *p = &data;
    if (!rank) {
        p = data;
        if (!p && tag != '*')
            p = inline_value;
    }
    return p;
}
unsigned Value::f_439e50() const { return rank; }
unsigned *Value::f_439e60() { return extra_counts ? extra_counts : &inline_count; }
unsigned char Value::f_439e70() const { return tag; }
void *Value::f_449040() {
    if (f_439e70() == 'b' && f_439e50() == 1)
        return f_439e30();
    return nullptr;
}
void *Value::f_449070() {
    if (f_439e70() == 'i' && f_439e50() == 1)
        return f_439e30();
    return nullptr;
}
void *Value::f_4490a0() {
    if (f_439e70() == 's' && f_439e50() == 1)
        return f_439e30();
    return nullptr;
}
void *Value::f_4490d0() {
    if (f_439e70() == 'h' && f_439e50() == 0)
        return f_439e30();
    return nullptr;
}
} // namespace script
