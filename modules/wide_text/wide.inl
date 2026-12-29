extern "C" {
extern const wchar_t fmt_57b4c8[];
extern const wchar_t fmt_57b4d4[];
extern const wchar_t fmt_57b4dc[];
extern const wchar_t fmt_57b4e4[];
extern const wchar_t fmt_57b4ec[];
extern const wchar_t fmt_57b500[];
extern const wchar_t fmt_57b4f4[];
extern const wchar_t fmt_57b508[];
extern const wchar_t fmt_57b514[];
}
// C runtime operations have independent compiled implementations in the service unit.
struct Provider {
    virtual void slot0() = 0;
    virtual void slot1() = 0;
    virtual void *take(unsigned) = 0;
    virtual void give(void *) = 0;
};
struct Allocation {
    unsigned bytes;
    Provider *owner;
};
extern "C" {
extern unsigned provider_limit;
extern Provider *primary_store, *large_store;
__declspec(noinline) __declspec(dllexport) Provider *__cdecl select_provider(unsigned count) {
    return count <= provider_limit ? primary_store : large_store;
}
void *__cdecl transfer_bytes(void *, const void *, unsigned);
void *__cdecl memset(void *, int, unsigned);
void *__cdecl clear_bytes(void *, int, unsigned);
int __cdecl wcscmp(const wchar_t *, const wchar_t *);
unsigned __cdecl wcslen(const wchar_t *);
const wchar_t *__cdecl find_sequence(const wchar_t *, const wchar_t *);
const wchar_t *__cdecl find_code(const wchar_t *, wchar_t);
const wchar_t *__cdecl find_reverse(const wchar_t *, wchar_t);
}
__declspec(dllexport) __declspec(noinline) void __cdecl f_43d710(void *data) {
    if (data) {
        auto *header = static_cast<Allocation *>(data) - 1;
        auto *owner = header->owner;
        owner->give(static_cast<u8 *>(data) - sizeof(Allocation));
    }
}
__declspec(dllexport) __declspec(noinline) void *__cdecl f_43d810(unsigned size) {
    void *p = nullptr;
    if (size) {
        const unsigned n = size + sizeof(Allocation);
        auto *provider = select_provider(n);
        auto *header = static_cast<Allocation *>(provider->take(n));
        header->bytes = size;
        header->owner = select_provider(n);
        p = header + 1;
    }
    return p;
}
__declspec(dllexport) __declspec(noinline) void __cdecl f_43b060(void *data) { f_43d710(data); }
__declspec(dllexport) __declspec(noinline) void *__cdecl f_43b070(unsigned size) { return f_43d810(size); }
static __forceinline unsigned *header(wchar_t *data) { return reinterpret_cast<unsigned *>(data) - 1; }
static __forceinline wchar_t *fresh(unsigned n) {
    auto *block = static_cast<unsigned *>(f_43b070(n * 2 + 4));
    *block = n;
    return reinterpret_cast<wchar_t *>(block + 1);
}
struct WideValue {
    void *dispatch;
    wchar_t *data;
    unsigned capacity, length;
    __declspec(dllexport) __declspec(noinline) void f_437a00(unsigned required);
    __declspec(dllexport) WideValue &f_436fb0(const WideValue &other);
    __declspec(dllexport) bool f_437710(const WideValue &other) const;
    __declspec(dllexport) bool f_437760(const WideValue &other) const;
    __declspec(dllexport) unsigned f_437e90() const;
    __declspec(dllexport) int f_437bf0(const WideValue &part) const;
    __declspec(dllexport) int f_437ce0(wchar_t c) const;
    __declspec(dllexport) __forceinline int f_437d10(wchar_t c, unsigned start) const;
    __declspec(dllexport) int f_437e30(wchar_t c) const;
    __declspec(dllexport) WideValue &f_436ff0(unsigned char input);
    __declspec(dllexport) WideValue &f_437080(short input);
    __declspec(dllexport) WideValue &f_437120(unsigned short input);
    __declspec(dllexport) WideValue &f_4371b0(int input);
    __declspec(dllexport) WideValue &f_437240(unsigned input);
    __declspec(dllexport) WideValue &f_4372d0(float input);
    __declspec(dllexport) WideValue &f_437370(double input);
    __declspec(dllexport) WideValue &f_4375d0(__int64 input);
    __declspec(dllexport) WideValue &f_437660(bool input);
    __forceinline int locate_text(const WideValue &part, unsigned start) const {
        if (start >= length)
            return -1;
        const wchar_t *hit = find_sequence(data + start, part.data);
        if (!hit)
            return -1;
        return int(hit - data);
    }

    __forceinline int locate_last(wchar_t c, unsigned start) const {
        if (start >= length)
            return -1;
        wchar_t tail = data[start + 1];
        data[start + 1] = 0;
        const wchar_t *hit = find_reverse(data, c);
        data[start + 1] = tail;
        if (!hit)
            return -1;
        return int(hit - data);
    }

    template <unsigned Fixed, class T>
    __forceinline WideValue &from_number(unsigned n, const wchar_t *pattern, const T &value) {
        auto *scratch = fresh(n);
        if constexpr (Fixed != 0 && Fixed <= 16)
            memset(scratch, 0, 2 * n);
        else
            clear_bytes(scratch, 0, 2 * n);
        f_438390(scratch, n, pattern, value);
        length = wcslen(scratch);
        f_437a00(length);
        transfer_bytes(data, scratch, 2 * (length + 1));
        if (scratch)
            f_43b060(header(scratch));
        return *this;
    }
};
void WideValue::f_437a00(unsigned required) {
    if (capacity && required <= capacity)
        return;
    capacity = required;
    unsigned n = required + 1;
    wchar_t *old = data;
    const unsigned prev = old ? *header(old) : 0;
    auto *next = fresh(n);
    const unsigned overlap = n < prev ? n : prev;
    transfer_bytes(next, old, overlap * 2);
    if (n > prev)
        clear_bytes(next + prev, 0, (n - prev) * 2);
    if (old)
        f_43b060(header(old));
    data = next;
}
WideValue &WideValue::f_436fb0(const WideValue &other) {
    if (this != &other) {
        length = other.length;
        f_437a00(length);
        transfer_bytes(data, other.data, 2 * (length + 1));
    }
    return *this;
}
bool WideValue::f_437710(const WideValue &other) const {
    return length == other.length && wcscmp(data, other.data) == 0;
}
bool WideValue::f_437760(const WideValue &other) const {
    return length != other.length || wcscmp(data, other.data) != 0;
}
unsigned WideValue::f_437e90() const { return length; }
int WideValue::f_437bf0(const WideValue &part) const { return locate_text(part, 0u); }
int WideValue::f_437ce0(wchar_t c) const { return f_437d10(c, 0u); }
int WideValue::f_437d10(wchar_t c, unsigned start) const {
    if (start >= length)
        return -1;
    auto *hit = find_code(data + start, c);
    if (!hit)
        return -1;
    return int(hit - data);
}
int WideValue::f_437e30(wchar_t c) const { return locate_last(c, length - 1); }

WideValue &WideValue::f_436ff0(unsigned char input) { return from_number<4>(4u, fmt_57b4c8, input); }
WideValue &WideValue::f_437080(short input) { return from_number<7>(7u, fmt_57b4d4, input); }
WideValue &WideValue::f_437120(unsigned short input) { return from_number<6>(6u, fmt_57b4dc, input); }
WideValue &WideValue::f_4371b0(int input) { return from_number<12>(12u, fmt_57b4e4, input); }
WideValue &WideValue::f_437240(unsigned input) { return from_number<11>(11u, fmt_57b4ec, input); }
WideValue &WideValue::f_4372d0(float input) { return from_number<48>(48u, fmt_57b500, input); }
WideValue &WideValue::f_437370(double input) { return from_number<318>(318u, fmt_57b500, input); }
WideValue &WideValue::f_4375d0(__int64 input) { return from_number<21>(21u, fmt_57b4f4, input); }
WideValue &WideValue::f_437660(bool input) {
    return from_number<0>(input ? 5u : 6u, input ? fmt_57b508 : fmt_57b514, input);
}
