namespace fluent807 {
struct Flags {
    unsigned vptr;
    unsigned char flag0,flag1,flag2,flag3,flag4;
    __declspec(dllexport) Flags* f_456d10(unsigned char x) { flag1=x; return this; }
    __declspec(dllexport) Flags* f_456d20(unsigned char x) { flag2=x; return this; }
};
struct Receiver {
    virtual void reserved();
    virtual void assign(const void*);
    unsigned char state[0x1c];
};
struct AssignmentSource {
    unsigned char prefix[8];
    unsigned char first[0x20],second[0x20];
};
struct Settings {
    unsigned char prefix[0x10];
    Receiver first,second;
    unsigned char between[8];
    Receiver third;
    unsigned char other[0x14];
    unsigned word8c,word90;
    unsigned char rest[0x11],marker;
    __declspec(dllexport) Settings* f_458430(unsigned char x) { marker=x; return this; }
    __declspec(dllexport) Settings* f_458450(unsigned x) { word90=x; return this; }
    __declspec(dllexport) Settings* f_458470(unsigned x) { word8c=x; return this; }
    __declspec(dllexport) Settings* f_458400(const AssignmentSource* x) {
        first.assign(x->first);
        second.assign(x->second);
        return this;
    }
    __declspec(dllexport) Settings* f_458490(const void* x) {
        third.assign(x);
        return this;
    }
};
static_assert(sizeof(Receiver)==0x20);
static_assert(__builtin_offsetof(Settings,third)==0x58);
static_assert(__builtin_offsetof(Settings,word8c)==0x8c);
static_assert(__builtin_offsetof(Settings,marker)==0xa5);
}
