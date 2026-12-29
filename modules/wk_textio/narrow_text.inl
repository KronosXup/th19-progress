extern "C" unsigned __cdecl strlen(const char *);

inline unsigned utf8_lead_width(signed char c) noexcept {
    unsigned n;
    if (c<0) {
        if (c&0x40) {
            if (c&0x20)
                n=(c&0x10)?4:3;
            else
                n=2;
        } else
            n=0;
    } else
        n=1;
    return n;
}
__declspec(dllexport) unsigned __cdecl f_441d10(const char *text,unsigned length) {
    unsigned total=0,pos=0;
    while (pos<length) {
        unsigned n;
        const auto c=static_cast<signed char>(text[pos]);
        if (c<0) {
            if (!(c&0x40)) break;
            if (c&0x20) n=(c&0x10)?4:3;
            else n=2;
        } else n=1;
        total+=(n&1)+(n>>1);
        pos+=n;
    }
    return total;
}
__declspec(dllexport) unsigned __cdecl f_441d70(const char *text,unsigned length) {
    unsigned total=0,pos=0;
    unsigned step=1;
    while (pos<length && step) {
        step=utf8_lead_width(static_cast<signed char>(text[pos]));
        pos+=step;
        ++total;
    }
    return total;
}

extern "C" const char *invalid_narrow;
struct NarrowValue {
    void *dispatch;
    const int *base_offsets;
    char *data;
    unsigned characters,bytes;
    __declspec(dllexport) NarrowValue *f_441a70(const char *text);
};
static_assert(__builtin_offsetof(NarrowValue,data)==8 &&
              __builtin_offsetof(NarrowValue,bytes)==16);
NarrowValue *NarrowValue::f_441a70(const char *text) {
    if (data==text) return this;
    if (data)
        f_43b060(reinterpret_cast<unsigned *>(data)-1);
    unsigned n=strlen(text);
    bytes=n;
    characters=f_441d70(text,n);
    if (n && !characters) {
        auto *block=static_cast<unsigned *>(f_43b070(9));
        *block=5;
        auto *dest=reinterpret_cast<char *>(block+1);
        memset(dest,0,5);
        data=dest;
        transfer_bytes(data,invalid_narrow,bytes+1);
        return this;
    }
    ++n;
    auto *block=static_cast<unsigned *>(f_43b070(n+4));
    *block=n;
    auto *dest=reinterpret_cast<char *>(block+1);
    clear_bytes(dest,0,n);
    data=dest;
    transfer_bytes(dest,text,bytes+1);
    return this;
}
