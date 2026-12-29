#include "checks.h"
#include "fields.h"
// Standalone client entry for initializing a selection context before pushing a page.
extern "C" __declspec(dllexport) void begin_selection(Selection* item, int count, bool wrap) {
    item->position = 0;
    item->count = count;
    item->depth = 0;
    item->excluded_count = 0;
    item->wrap = wrap;
}
