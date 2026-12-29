#include "env.h"
extern "C" int __cdecl strcmp(const char *, const char *);
int Archive::find(const char *name) {
    int low = 0, high = count - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;
        int c = strcmp(name, items[mid].name);
        if (!c)
            return mid;
        if (c < 0)
            high = mid - 1;
        else
            low = mid + 1;
    }
    return -1;
}
int Archive::f_56bab0(const char *name) { return find(name); }
void Context::f_436a40(const char *name) { active->section = archive->find(name); }
int Archive::f_56beb0(Context *o, const char *name) {
    o->archive = this;
    o->f_436a40(name);
    o->active->position = 0;
    o->active->time = 0;
    return 0;
}
int Context::f_56bf30(const char *name) {
    f_436a40(name);
    active->position = 0;
    active->time = 0;
    return 0;
}
Instruction *Frame::instruction() {
    if (position == -1 || section == -1)
        return nullptr;
    return reinterpret_cast<Instruction *>(
        reinterpret_cast<Byte *>(owner->archive->items[section].section + 1) + position);
}
Instruction *Frame::f_56bef0() { return instruction(); }
int Stack::f_56bc00(int bytes) {
    int old = top;
    if (top + bytes >= 4096)
        return -1;
    top += bytes;
    storage[top / 4].i = base;
    top += 4;
    base = old;
    return 0;
}
__forceinline int Stack::copy(int offset, Value *out, char type) {
    offset += 4;
    out->i = *reinterpret_cast<int *>(at(top + offset));
    char old = *reinterpret_cast<char *>(at(top + offset - 4));
    switch (old) {
    case 'f':
        if (type == 'i')
            out->i = int(out->f);
        break;
    case 'i':
        if (type == 'f')
            out->f = float(out->i);
        break;
    }
    return 0;
}
int Stack::f_56bc50(int off, Value *out, char type) { return copy(off, out, type); }
int Frame::f_56b650(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        int value = p->args()[n].i;
        if (value >= 0)
            return stack.local(value)->i;
        if (value >= -100) {
            Value out;
            stack.copy(value * 8, &out, 'i');
            return out.i;
        }
        return owner->resolve_int(value);
    }
    return p->args()[n].i;
}
int Frame::f_56b900(int n, int value) {
    if (instruction()->resolves(n)) {
        if (value >= 0)
            return stack.local(value)->i;
        if (value >= -100) {
            Value out;
            stack.copy(value * 8, &out, 'i');
            return out.i;
        }
        return owner->resolve_int(value);
    }
    return value;
}
float Frame::f_56b770(int n) {
    auto *p = instruction();
    float value = p->args()[n].f;
    if (p->resolves(n)) {
        if (value >= 0.f)
            return stack.local(int(value))->f;
        if (value <= -1.f && value >= -100.f) {
            Value out;
            stack.copy(int(value * 8.f), &out, 'f');
            return out.f;
        }
        return owner->resolve_float(int(value));
    }
    return value;
}
int *Frame::f_56b700(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        int v = p->args()[n].i;
        if (v >= 0)
            return &stack.local(v)->i;
        return owner->resolve_idst(v);
    }
    return nullptr;
}
float *Frame::f_56b870(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        float v = p->args()[n].f;
        if (v >= 0.f)
            return &stack.local(static_cast<int>(p->args()[n].f))->f;
        return owner->resolve_fdst(int(v));
    }
    return nullptr;
}
int Enemy::f_50c1b0(int n) { return context->active->f_56b650(n); }
float Enemy::f_50c1d0(int n) { return context->active->f_56b770(n); }
int *Enemy::f_50d050(int n) { return context->active->f_56b700(0); }
float *Enemy::f_50d060(int n) { return context->active->f_56b870(n); }
extern "C" __declspec(dllexport) float read_enemy_float(Enemy *enemy, int n) { return enemy->f_50c1d0(n); }
#include "ecl_steps.inl"

#include "runtime_context.inl"

#include "arguments.inl"
