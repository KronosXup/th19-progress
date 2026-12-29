extern "C" {
extern const float serializer_zero_float;
extern const double serializer_zero_double;
}
namespace serialize807 {
struct Writer {
    unsigned char prefix[12];
    int cursor;
    unsigned char* buffer;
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
}
