#include "checks.h"
#include "fields.h"
// Standalone client entry for initializing a selection context before pushing a page.
extern "C" __declspec(dllexport) void begin_selection(Selection *item, int count, bool wrap) {
    item->position = 0;
    item->count = count;
    item->depth = 0;
    item->excluded_count = 0;
    item->wrap = wrap;
}

extern "C" {
int menu_index807;
}

#include <intrin.h>
struct PoolArena {
    unsigned char *cursor;
    unsigned char *limit;
    unsigned calls;
    unsigned last;
};
extern "C" {
PoolArena pool_arena;
}
extern "C" __declspec(noinline) void *__cdecl pool_allocate(unsigned n) {
    auto *p = pool_arena.cursor;
    if (!p || p > pool_arena.limit || n > static_cast<unsigned>(pool_arena.limit - p))
        __fastfail(7);
    pool_arena.cursor += n;
    ++pool_arena.calls;
    pool_arena.last = n;
    return p;
}

#include "tagged807.h"
namespace tagged807 {
// Restricted non-owning service fixtures for the standalone comparison image.
// The full engine may own recursive arrays; invoking that path here is a usage error.
void Value::release_storage(void *p, unsigned depth) {
    if (p || depth || data || extra_counts)
        __fastfail(8);
}
void Value::initialize(const void *p, unsigned char t, unsigned char k, unsigned r,
                       const unsigned *extents, unsigned char copy) {
    if (copy || r > 1 || extra_counts)
        __fastfail(8);
    if (t == 0x2a || !extents || (!p && *extents)) {
        data = nullptr;
        tag = 0x2a;
        subtag = 0;
        rank = 0;
        inline_count = 0;
    } else {
        data = const_cast<void *>(p);
        tag = t;
        subtag = k;
        rank = r;
        inline_count = *extents;
    }
}
} // namespace tagged807

namespace tagged807 {
void *Value::address() {
    void *p = data;
    if (!p && tag != '*' && !rank)
        p = inline_value;
    return p;
}
unsigned Value::dimensions() const { return rank; }
unsigned *Value::extents() { return extra_counts ? extra_counts : &inline_count; }
unsigned char Value::kind() const { return tag; }
} // namespace tagged807
