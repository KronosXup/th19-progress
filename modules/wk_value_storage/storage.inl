#include "storage.h"
namespace script {
static inline unsigned *allocate_words(unsigned count) {
    auto *header = static_cast<unsigned *>(f_43b070(count * sizeof(unsigned) + sizeof(unsigned)));
    *header = count;
    auto *data = header + 1;
    clear_bytes(data, 0, count * sizeof(unsigned));
    return data;
}
void Value::f_43a5b0(const unsigned *counts, unsigned depth) {
    if (counts) {
        rank = depth;
        if (rank <= 1) {
            inline_count = *counts;
            return;
        }
        unsigned bytes = depth * 4;
        auto *p = static_cast<unsigned *>(f_43b070(bytes + 4));
        *p++ = depth;
        clear_bytes(p, 0, bytes);
        extra_counts = p;
        for (unsigned i = 0; i < depth; ++i)
            extra_counts[i] = counts[i];
    } else {
        rank = 0;
        inline_count = 0;
        extra_counts = nullptr;
    }
}
void Value::f_43a670(const void *p, unsigned char type, unsigned char code, unsigned depth,
                     const unsigned *counts, unsigned char copy) {
    if (type != '*' && (!counts || (!p && *counts))) {
        copy = 0;
        counts = nullptr;
        depth = 0;
        code = 0;
        type = '*';
        p = nullptr;
    }
    tag = type;
    subtag = code;
    extra_counts = nullptr;
    f_43a5b0(counts, depth);
    data = nullptr;
    if (!copy) {
        store(p);
        return;
    }
    if (!p)
        return;
    switch (tag) {
    case 'b':
    case 'o':
    case 'k':
    case 'i':
    case 'l':
    case 'f':
    case 'd':
        if (!rank) {
            store(p);
            return;
        }
        [[fallthrough]];
    case 'D':
    case 'c':
    case 'h':
    case 's':
    case 'z':
        clone(p, &data, 0);
        break;
    }
}
void *IntTree::copy(void *, const void *input, const unsigned *lengths, unsigned char type, unsigned depth,
                    unsigned level) {
    if (depth && level < depth - 1) {
        auto **list = reinterpret_cast<void **>(allocate_words(lengths[level]));
        auto *src = static_cast<void *const *>(input);
        for (int i = 0; i < static_cast<int>(lengths[level]); ++i)
            list[i] = copy(list[i], src[i], lengths, type, depth, level + 1);
        return list;
    }
    int n = static_cast<int>(lengths[level]);
    if (!n)
        return nullptr;
    auto *values = allocate_words(n);
    auto *src = static_cast<const unsigned *>(input);
    for (int i = 0; i < n; ++i)
        values[i] = src[i];
    return values;
}
void *Value::f_449140() {
    auto *counts = extents();
    auto depth = dimensions();
    auto type = kind();
    auto *payload = address();
    if (type == 'i' && depth) {
        IntTree converter;
        return converter.copy(nullptr, payload, counts, 'i', depth, 0);
    }
    return nullptr;
}
} // namespace script
