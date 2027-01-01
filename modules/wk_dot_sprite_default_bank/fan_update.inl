// Gameplay animation's fixed fan: center, 31 rim points, and a closing copy.
struct FanVertex {
    Vec at;
    float rhw;
    Color color;
    float u,v;
};
struct FanMesh {
    FanVertex vertices[33];
    float radii[33], radial_steps[33];
    float scroll,secondary_scroll;
    unsigned trailing;
    void step_uv(FanVertex &v) {
        v.u+=scroll;
        if (v.u<0.f) for(auto &p:vertices) p.u+=1.f;
        v.v+=scroll;
        if (v.v<0.f) for(auto &p:vertices) p.v+=1.f;
    }
};
static_assert(sizeof(FanVertex)==28 && __builtin_offsetof(FanMesh,scroll)==0x4a4);
extern "C" double __cdecl runtime_cos(double);
__declspec(dllexport) int __cdecl support_4ca430(Object *o) {
    auto &mesh=*static_cast<FanMesh *>(o->buffer);
    auto &center=mesh.vertices[0];
    center.at=o->world+o->pos;
    mesh.step_uv(center);
    center.color=o->particle_color;
    float angle=-3.14159265358979323846f;
    for(int i=1;i<=31;++i) {
        auto &v=mesh.vertices[i];
        mesh.step_uv(v);
        v.color=o->particle_color;
        v.color.parts.a=0;
        mesh.radii[i]+=mesh.radial_steps[i];
        float radius=mesh.radii[i];
        v.at.x=float(runtime_cos(double(angle))*double(radius));
        v.at.y=float(runtime_sin(double(angle))*double(radius));
        v.at=(o->world+o->pos)+v.at;
        angle+=6.28318530717958647692f/31.f;
    }
    mesh.vertices[32]=mesh.vertices[1];
    return 0;
}
