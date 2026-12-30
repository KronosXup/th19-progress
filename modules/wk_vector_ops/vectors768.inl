namespace vec768 {
struct Pair {
    float x,y;
    __declspec(dllexport) Pair *f_406a20() { x=0.0f; y=0.0f; return this; }
};
struct Quad {
    float a,b,c,d;
    __declspec(dllexport) Quad *f_407650() { a=0.0f; b=0.0f; c=0.0f; d=0.0f; return this; }
};

struct Triple {
    float x,y,z;
    Triple() = default;
    void clear() { x = 0.0f; y = 0.0f; z = 0.0f; }
    inline Triple(float a,float b,float c) : x(a),y(b),z(c) {}
    __declspec(noinline) Triple f_407350(float divisor) const;
};
Triple Triple::f_407350(float divisor) const {
    return {x/divisor,y/divisor,z/divisor};
}
extern "C" __declspec(dllexport) void divide_vec(Triple *out,const Triple *in,float divisor) {
    *out=in->f_407350(divisor);
}
}
