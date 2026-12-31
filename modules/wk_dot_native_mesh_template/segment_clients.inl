
extern "C" Bank *segment_bank;

inline void assign_segments(Object &obj, int count, bool fixed) {
    auto *samples = allocate_points(obj, count, __FILE__);
    if (count > 2) {
        obj.style = 12;
        if (fixed)
            obj.style_index = 3;
        obj.integers[0] = count;
        for (int i = 0; i < 2 * count; ++i) {
            samples[i].z = 0.f;
            samples[i].w = 1.f;
            samples[i].color = ~0u;
        }
    } else {
        obj.style = 0;
    }
}
inline Object *start_path(Handle *out, int script, int layer) {
    create_at_layer(segment_bank, out, segment_bank->number, {script, layer});
    auto *obj = animation->lookup(*out);
    if (!obj)
        out->v = 0;
    return obj;
}
__declspec(dllexport) Handle *__stdcall start_fixed_strip(Handle *out, int count, int) {
    auto *obj = start_path(out, 105, 39);
    assign_segments(*obj, count, true);
    return out;
}
__declspec(dllexport) Handle *__stdcall start_script_strip(Handle *out, int count, int script) {
    auto *obj = start_path(out, script, 40);
    assign_segments(*obj, count, false);
    return out;
}
