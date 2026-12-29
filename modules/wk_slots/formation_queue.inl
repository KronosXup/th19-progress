struct Node {
    Record *object;
    Node *next, *previous;
    void *owner;
    __forceinline void reset(Record *p) {
        object = p;
        previous = nullptr;
        next = nullptr;
        owner = nullptr;
    }
};
// Compare a pointer value with a value-initialized pointer before bulk clearing.
// A generic nonzero value takes the counted assignment loop.
extern "C" int __cdecl memcmp(const void *, const void *, unsigned);
extern "C" void *__cdecl memset(void *, int, unsigned);
template <class T> __forceinline bool zero_bits(const T &value) {
    constexpr T zero{};
    return memcmp(&value, &zero, sizeof(T)) == 0;
}
template <class T> __forceinline void clear_all(T *items, unsigned count) {
    memset(items, 0, count * sizeof(T));
}
template <class T, unsigned N> __forceinline void fill_slots(T (&items)[N], const T &value) {
    T *dst = items;
    if (zero_bits(value)) {
        clear_all(dst, N);
        return;
    }
    for (unsigned left = N; left > 0; --left, ++dst)
        *dst = value;
}
struct Queue {
    Node head;
    Node *tail;
    Node *nexts[4];
    int level;
    __declspec(noinline) void reset(Record *value) {
        head.reset(value);
        tail = &head;
        level = 0;
        fill_slots(nexts, static_cast<Node *>(nullptr));
    }
};

extern "C" __declspec(dllexport) void reset_queue(Queue *q, Record *value) { q->reset(value); }
