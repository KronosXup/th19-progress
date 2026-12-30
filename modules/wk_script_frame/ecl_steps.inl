// This is a CPU-only interpreter for bounded numeric test programs. A call into a device,
// a game-specific opcode, an active interpolator or a malformed stack stops the test.
namespace Numeric {
__declspec(noreturn) inline void unsupported() { __fastfail(8); }
inline void push(Stack &s, int a) {
    if (unsigned(s.top) > 4088)
        unsupported();
    s.at(s.top)[0] = 'i';
    s.top += 4;
    s.storage[s.top / 4].i = a;
    s.top += 4;
}
inline void push(Stack &s, float a) {
    if (unsigned(s.top) > 4088)
        unsupported();
    s.at(s.top)[0] = 'f';
    s.top += 4;
    s.storage[s.top / 4].f = a;
    s.top += 4;
}
// Value writes occur between the two stack pointer changes. The destination may be a VM slot.
template <class T> inline void store_top(Stack &stack, T *destination) {
    if (stack.top < 8 || stack.top > 4096)
        unsupported();
    stack.top -= sizeof(Value);
    auto value = stack.storage[stack.top / sizeof(Value)];
    if constexpr (std::is_same_v<T, int>)
        *destination = value.i;
    else
        *destination = value.f;
    stack.top -= sizeof(Value);
    auto tag = *stack.at(stack.top);
    if constexpr (std::is_same_v<T, int>) {
        if (tag == 'f')
            *destination = int(value.f);
    } else {
        if (tag == 'i')
            *destination = float(value.i);
    }
}
inline Value pop(Stack &s, char type) {
    if (s.top < 8 || s.top > 4096)
        unsupported();
    Value v;
    s.copy(-8, &v, type);
    s.top -= 8;
    return v;
}
__forceinline int integral(Stack &s) { return pop(s, 'i').i; }
__forceinline float scalar(Stack &s) { return pop(s, 'f').f; }
template <class V> __forceinline int compare(V a, V b, int k) {
    switch (k) {
    case 0:
        return a == b;
    case 1:
        return a != b;
    case 2:
        return a < b;
    case 3:
        return a <= b;
    case 4:
        return a > b;
    case 5:
        return a >= b;
    }
    unsupported();
}
void binary(Stack &s, int opcode) {
    if (opcode >= 59 && opcode <= 70) {
        if (opcode & 1) {
            int b = integral(s);
            int a = integral(s);
            push(s, compare(a, b, (opcode - 59) / 2));
        } else {
            float b = scalar(s);
            float a = scalar(s);
            push(s, compare(a, b, (opcode - 60) / 2));
        }
        return;
    }
    if (opcode >= 51 && opcode <= 57 && (opcode & 1)) {
        float b = scalar(s);
        float a = scalar(s);
        switch (opcode) {
        case 51:
            push(s, a + b);
            return;
        case 53:
            push(s, a - b);
            return;
        case 55:
            push(s, a * b);
            return;
        case 57:
            push(s, a / b);
            return;
        }
    }
    int b = integral(s);
    int a = integral(s);
    switch (opcode) {
    case 50:
        push(s, int(unsigned(a) + unsigned(b)));
        return;
    case 52:
        push(s, int(unsigned(a) - unsigned(b)));
        return;
    case 54:
        push(s, int(unsigned(a) * unsigned(b)));
        return;
    case 56:
    case 58:
        if (b == 0 || (a == (-2147483647 - 1) && b == -1))
            unsupported();
        push(s, opcode == 56 ? a / b : a % b);
        return;
    case 73:
        push(s, int(a || b));
        return;
    case 74:
        push(s, int(a && b));
        return;
    case 75:
        push(s, a ^ b);
        return;
    case 76:
        push(s, a | b);
        return;
    case 77:
        push(s, a & b);
        return;
    }
    unsupported();
}
} // namespace Numeric
int Frame::step(float delta) {
    using namespace Numeric;
    Instruction *p = instruction();
    if (!p)
        return -1;
    int budget = 4096;
    while (float(p->time) <= time) {
        if (--budget == 0 || p->size < sizeof(Instruction))
            unsupported();
        if (rank & p->detail[0]) {
            bool drop = true;
            switch (p->id) {
            case 0:
            case 22:
            case 30:
            case 31:
                break;
            case 1:
                position = -1;
                section = -1;
                return -1;
            case 10: {
                int saved_base = stack.base;
                stack.top -= 4;
                stack.base = stack.storage[stack.top / 4].i;
                stack.top = saved_base;
                if (!saved_base) {
                    position = -1;
                    section = -1;
                    return -1;
                }
                stack.top -= 4;
                section = stack.storage[stack.top / 4].i;
                stack.top -= 4;
                position = stack.storage[stack.top / 4].i;
                stack.top -= 4;
                time = stack.storage[stack.top / 4].f;
                stack.top -= 4;
                stack.top = stack.storage[stack.top / 4].i;
                p = instruction();
                if (!p || position < 0) {
                    position = -1;
                    section = -1;
                    return -1;
                }
                break;
            }
            case 11:
                p->detail[2] = 0;
                if (enter_section(this, 0, nullptr)) {
                    position = -1;
                    section = -1;
                    return -1;
                }
                p = instruction();
                if (!p)
                    return -1;
                continue;
            case 15:
                owner->f_5682d0(-1, 0);
                drop = false;
                break;
            case 16: {
                int nameBytes = p->args()[0].i;
                int id = f_568540(1, p->args()[(nameBytes + 4) / 4].i);
                owner->f_5682d0(id, 1);
                drop = false;
                break;
            }
            case 12:
            case 13:
            case 14: {
                bool taken = p->id == 12 || (integral(stack) != 0) == (p->id == 14);
                if (taken) {
                    time = float(p->args()[1].i);
                    position += p->args()[0].i;
                    p = instruction();
                    if (!p)
                        unsupported();
                    continue;
                }
                break;
            }
            case 23:
                time -= float(f_56b650(0));
                break;
            case 24:
                time -= f_56b770(0);
                break;
            case 40:
                stack.f_56bc00(f_56b650(0));
                break;
            case 41: {
                if (stack.top < 4 || stack.top > 4096)
                    unsupported();
                int old = stack.base;
                stack.top -= 4;
                stack.base = stack.storage[stack.top / 4].i;
                stack.top = old;
                break;
            }
            case 42: {
                int v = p->args()[0].i;
                if (p->resolves(0))
                    v = v < 0 && v >= -100 ? integral(stack) : f_56b650(0);
                push(stack, v);
                drop = false;
                break;
            }
            case 43: {
                int *out = f_56b700(0);
                if (!out)
                    unsupported();
                store_top(stack, out);
                drop = false;
                break;
            }
            case 44: {
                float v = p->args()[0].f;
                if (p->resolves(0))
                    v = v <= -1.f && v >= -100.f ? scalar(stack) : f_56b770(0);
                push(stack, v);
                drop = false;
                break;
            }
            case 45: {
                float *out = f_56b870(0);
                if (!out)
                    unsupported();
                store_top(stack, out);
                drop = false;
                break;
            }
            case 71:
                push(stack, int(!integral(stack)));
                drop = false;
                break;
            case 72:
                push(stack, int(scalar(stack) == 0.f));
                drop = false;
                break;
            case 78: {
                int prior = f_56b650(0);
                auto *out = f_56b700(0);
                if (!out)
                    unsupported();
                *out = int(unsigned(prior) - 1);
                push(stack, prior);
                drop = false;
                break;
            }
            case 83:
                push(stack, int(0u - unsigned(integral(stack))));
                drop = false;
                break;
            case 84:
                push(stack, -scalar(stack));
                drop = false;
                break;
            default:
                if ((p->id >= 50 && p->id <= 70) || (p->id >= 73 && p->id <= 77))
                    binary(stack, p->id);
                else
                    unsupported();
                if (p->id >= 50 && p->id <= 58)
                    p->detail[2] = 0;
                drop = false;
                break;
            }
            if (drop && p->detail[2]) {
                stack.top -= int(p->detail[2]);
                if (unsigned(stack.top) > 4096)
                    unsupported();
            }
        }
        position += p->size;
        p = reinterpret_cast<Instruction *>(reinterpret_cast<Byte *>(p) + p->size);
    }
    time += delta;
    for (int i = 0; i < 8; i++)
        if (lines[i].frames)
            unsupported();
    return 0;
}
__forceinline void discard(void *p) {
    StreamLock held(allocation_guard);
    if (!held.acquired())
        raise_error(5);
    free_frame(p);
}
int Context::f_56b4e0(float delta) {
    int first = 1;
    for (auto *link = &head; link;) {
        auto *next = link->next;
        active = link->item;
        if (first) {
            if (active->step(delta))
                return -1;
            first = 0;
        } else if (active->step(delta)) {
            if (active)
                discard(active);
            link->detach();
            discard(link);
        }
        link = next;
    }
    active = &primary;
    return 0;
}
// The harness locates the member entry independently. This ordinary client supplies the floating ABI.
extern "C" __declspec(dllexport) int update_ecl(Context *p, float rate) { return p->f_56b4e0(rate); }
