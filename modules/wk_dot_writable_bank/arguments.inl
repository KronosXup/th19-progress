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
inline int Stack::consume(Value *out, char kind) {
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
int Enemy::f_50d230(int slot,int operand) { Frame &f=*context->active;
    if(f.instruction()->resolves(slot)) {
      if(operand>=0) return f.stack.local(operand)->i;
      Value out;
      if(operand>=-100) { f.stack.copy(operand*8,&out,'i'); } else { out.i=f.owner->resolve_int(int(operand)); }
      return out.i;
    }
    return operand;
}
float  Enemy::f_50d140(int slot,float operand) { Frame &f=*context->active;
    if(f.instruction()->resolves(slot)) {
      if(operand>=0) return f.stack.local(int(operand))->f;
      Value out;
      if(operand<=-1.f && operand>=-100.f) { f.stack.copy(int(operand*8.f),&out,'f'); } else { out.f=f.owner->resolve_float(int(operand)); }
      return out.f;
    }
    return operand;
}

// Real spawn command consumes two position values followed by three scalar arguments.
extern "C" __declspec(dllexport) void decode_spawn_parameters(Enemy *enemy,SpawnRequest *request,const Value *args) {
    request->origin.x=enemy->f_50d140(1,args[0].f);
    request->origin.y=enemy->f_50d140(2,args[1].f);
    request->parameter3=enemy->f_50d230(3,args[2].i);
    request->parameter4=enemy->f_50d230(4,args[3].i);
    request->parameter5=enemy->f_50d230(5,args[4].i);
}
