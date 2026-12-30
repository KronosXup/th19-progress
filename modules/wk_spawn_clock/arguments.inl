// Operand forms that consume an argument from the VM stack, distinct from the non-consuming readers.
FrameLink *Context::f_5682a0(int key) {
    for (FrameLink *p = &head; p; p = p->next)
        if (p->item->unknown == key)
            return p;
    return nullptr;
}
float *Frame::f_5683f0(Instruction *p, int base, int n) {
    if (p->resolves(n)) {
        float v = p->args()[n].f;
        if (v >= 0)
            return reinterpret_cast<float *>(stack.at(base + static_cast<int>(p->args()[n].f)));
        return owner->resolve_fdst(int(v));
    }
    return nullptr;
}
__forceinline int Stack::consume(Value *out, char kind) {
    int p = top - 4;
    top = p;
    int value = storage[p / 4].i;
    top = p - 4;
    out->i = value;
    switch (char(*at(top))) {
    case 'f':
        if (kind == 'i')
            out->i = int(out->f);
        break;
    case 'i':
        if (kind == 'f')
            out->f = float(out->i);
        break;
    }
    return 0;
}
int Frame::f_568540(int n, int value) {
    if (instruction()->resolves(n)) {
        if (value >= 0)
            return stack.local(value)->i;
        if (value >= -100) {
            Value out;
            stack.consume(&out, 'i');
            return out.i;
        }
        return owner->resolve_int(value);
    }
    return value;
}
float Frame::f_568440(int n, float value) {
    if (instruction()->resolves(n)) {
        if (value >= 0.f)
            return stack.local(int(value))->f;
        if (value <= -1.f && value >= -100.f) {
            Value out;
            stack.consume(&out, 'f');
            return out.f;
        }
        return owner->resolve_float(int(value));
    }
    return value;
}
int Frame::f_568710(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        int value = p->args()[n].i;
        if (value >= 0)
            return reinterpret_cast<Value *>(stack.at(stack.base) + value)->i;
        if (value >= -100) {
            Value out;
            stack.consume(&out, 'i');
            return out.i;
        }
        return owner->resolve_int(value);
    }
    return p->args()[n].i;
}
float Frame::f_568600(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        float value = p->args()[n].f;
        if (value >= 0.f)
            return stack.local(static_cast<int>(p->args()[n].f))->f;
        if (value <= -1.f && value >= -100.f) {
            Value out;
            stack.consume(&out, 'f');
            return out.f;
        }
        return owner->resolve_float(int(value));
    }
    return p->args()[n].f;
}
// Force ordinary outside clients for the observed constant-index forms, without changing the accessors.
extern "C" __declspec(dllexport) float *interpolation_destination(Frame *p, Instruction *ins, int base) {
    return p->f_5683f0(ins, base, 1);
}
extern "C" __declspec(dllexport) float read_scalar_arg(Frame *p, int slot, float value) {
    return p->f_568440(slot, value);
}
extern "C" __declspec(dllexport) int first_integer_arg(Frame *p) { return p->f_568710(0); }
extern "C" __declspec(dllexport) float first_float_arg(Frame *p) { return p->f_568600(0); }
