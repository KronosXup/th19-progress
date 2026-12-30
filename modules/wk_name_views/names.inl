#include "names.h"
namespace script_names {
inline Record *Table::lookup(const char *key) {
    Record *p = entries;
    if (p)
        for (int n = count; n > 0; --n, ++p)
            if (!compare_names(key, p->name))
                return p;
    return nullptr;
}
Record *Table::f_55e390(const char *key) { return lookup(key); }
void *Table::f_55e690(const char *key) {
    Record *p = lookup(key);
    return p ? p->value : nullptr;
}
} // namespace script_names
