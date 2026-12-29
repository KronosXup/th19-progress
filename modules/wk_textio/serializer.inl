extern "C" {
extern const float serializer_zero_float;
extern const double serializer_zero_double;
}
namespace serialize807 {
struct Writer {
    unsigned char prefix[12];
    int cursor;
    unsigned char* buffer;
    inline void append(u8 b) { buffer[cursor]=b; ++cursor; }
    __declspec(dllexport) void f_4402a0(const u8 *input,int count,bool unused);
    __declspec(dllexport) bool f_4409c0(u8 value,bool type);

    __declspec(dllexport) __declspec(noinline) unsigned f_43f240(unsigned char value,unsigned char marker) {
        unsigned overhead=marker ? f_43f240(0,0) : 0;
        unsigned payload=(!value && marker) ? 0u : 1u;
        return overhead+payload;
    }
    __declspec(dllexport) unsigned f_43f280(unsigned short value,unsigned char marker) {
        const unsigned overhead=marker;
        unsigned payload=(!value && marker) ? 0u : 2u;
        return payload+overhead;
    }
    __declspec(dllexport) unsigned f_43f340(float value,unsigned char marker) {
        const unsigned overhead=marker;
        unsigned payload=(value==serializer_zero_float && marker) ? 0u : 4u;
        return payload+overhead;
    }
    __declspec(dllexport) unsigned f_43f380(double value,unsigned char marker) {
        const unsigned overhead=marker;
        unsigned payload=(value==serializer_zero_double && marker) ? 0u : 8u;
        return payload+overhead;
    }
    __declspec(dllexport) bool f_43e9b0(unsigned char value,int) {
        buffer[cursor]=value;
        ++cursor;
        return true;
    }
    __declspec(dllexport) void f_43f200(const unsigned char* source,int size) {
        auto* out=buffer+cursor;
        int left=size;
        while (--left>=0) { *out++=source[left]; }
        cursor+=size;
    }
};

static_assert(__builtin_offsetof(Writer,cursor)==12 && __builtin_offsetof(Writer,buffer)==16);
void Writer::f_4402a0(const u8 *input,int count,bool) {
    const int bytes = count / 8;
    const int alloc = (count & 7) ? bytes + 1 : bytes;
    auto *block=static_cast<int*>(f_43b070(alloc+4));
    *block=alloc;
    auto *scratch=reinterpret_cast<u8*>(block+1);
    clear_bytes(scratch,0,alloc);
    int read=0,i=0;
    for(;i<bytes;++i) { u8 &dest=scratch[i];
        if(input[read++])dest|=1;
        if(input[read++])dest|=2;
        if(input[read++])dest|=4;
        if(input[read++])dest|=8;
        if(input[read++])dest|=16;
        if(input[read++])dest|=32;
        if(input[read++])dest|=64;
        if(input[read++])dest|=128;
    }
    if(read<count) {
        int j=0;
        do {
            if(input[read])scratch[i]|=u8(1u<<j);
            ++read; ++j;
        }while(read<count);
        ++i;
    }
    for(int j=0;j<i;++j)append(scratch[j]);
    if(scratch)f_43b060(reinterpret_cast<int*>(scratch)-1);
}
bool Writer::f_4409c0(u8 value,bool type) {
    if(type) {
        if(!value) value=0x22; else f_4409c0(3,false);
    }
    append(value);
    return true;
}

}
