// Indexed scripts supplied to this numeric subset are prevalidated, with a terminal sentinel.
// No output is accepted after unsupported operations or a non-terminating control loop.
extern "C" __declspec(noreturn) void __fastfail(unsigned);
namespace Script {
__declspec(noreturn) void unsupported() { __fastfail(8); }
union Word {
    int i;
    float f;
};
struct Command {
    short op;
    unsigned short size;
    short frame;
    unsigned short mask;
    Word &arg(unsigned slot) { return reinterpret_cast<Word *>(this + 1)[slot]; }
    int integer(Object &o, unsigned n) {
        int v = arg(n).i;
        return (mask & (1u << n)) ? o.f_4c1600(v) : v;
    }
    float number(Object &o, unsigned n) {
        float v = arg(n).f;
        return (mask & (1u << n)) ? o.f_4c1760(v) : v;
    }
    int &idst(Object &o) { return *o.f_4c1400(&arg(0).i, mask, 0); }
    float &fdst(Object &o) { return *o.f_4c14c0(&arg(0).f, mask, 0); }
    template <typename T> bool compare(T a, T b) {
        switch ((op - 202) / 2) {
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
        default:
            unsupported();
        }
    }
    bool branch(Object &o) {
        if (op & 1) {
            float a = number(o, 0);
            float b = number(o, 1);
            return compare(a, b);
        }
        int a = integer(o, 0);
        int b = integer(o, 1);
        return compare(a, b);
    }
    void calculate(Object &o) {
        if (op == 122) {
            int v = int(rng4.bounded(unsigned(integer(o, 1))));
            idst(o) = v;
        } else if (op == 123) {
            float v = rng4.scaled(number(o, 1));
            fdst(o) = v;
        } else if (op & 1) {
            float a = number(o, 1);
            if (op == 101) {
                fdst(o) = a;
                return;
            }
            float b = op >= 113 ? number(o, 2) : a;
            float &p = fdst(o);
            if (op < 113)
                a = p;
            switch (op) {
            case 103:
            case 113:
                p = b + a;
                break;
            case 105:
            case 115:
                p = a - b;
                break;
            case 107:
            case 117:
                p = b * a;
                break;
            case 109:
            case 119:
                p = a / b;
                break;
            default:
                unsupported();
            }
        } else {
            int a = integer(o, 1);
            if (op == 100) {
                idst(o) = a;
                return;
            }
            int b = op >= 112 ? integer(o, 2) : a;
            int &p = idst(o);
            if (op < 112)
                a = p;
            switch (op) {
            case 102:
            case 112:
                p = int(unsigned(a) + unsigned(b));
                break;
            case 104:
            case 114:
                p = int(unsigned(a) - unsigned(b));
                break;
            case 106:
            case 116:
                p = int(unsigned(a) * unsigned(b));
                break;
            case 108:
            case 118:
            case 110:
            case 120:
                if (!b || (unsigned(a) == 0x80000000u && b == -1))
                    unsupported();
                p = (op == 108 || op == 118) ? a / b : a % b;
                break;
            default:
                unsupported();
            }
        }
    }
};
static_assert(sizeof(Command) == 8);
Command &fetch(u8 *program, int offset) { return *reinterpret_cast<Command *>(program + offset); }
int find_event(u8 *program, int event) {
    int fallback = -1;
    int offset = 0;
    for (int limit = 0; limit < 4096; limit++) {
        Command &candidate = fetch(program, offset);
        if (candidate.op == -1)
            return fallback;
        if (candidate.op == 5) {
            int tag = candidate.arg(0).i;
            if (tag == event)
                return offset;
            if (tag == -1)
                fallback = offset;
        }
        if (candidate.size < sizeof(Command))
            unsupported();
        offset += candidate.size;
    }
    unsupported();
}
void require_idle(Object &o) {
    // Rendering callbacks and active interpolators are intentionally out of scope.
    if (o.post || o.camera || (o.flags & 0x8080) || o.style == 9 || o.style == 13 || o.style == 14 ||
        o.style == 24 || o.style == 25)
        unsupported();
    const unsigned inactive[] = {0xe0u,  0x138u, 0x168u, 0x234u, 0x278u, 0x2bcu,
                                 0x1c0u, 0x1f0u, 0x314u, 0x344u, 0x374u, 0x3a4u};
    for (unsigned field : inactive) {
        auto p = reinterpret_cast<const u8 *>(&o) + field;
        if (p[0] | p[1] | p[2] | p[3])
            unsupported();
    }
}
} // namespace Script
int Object::execute() {
    using namespace Script;
    if (update)
        unsupported();
    if (position < 0 || (flags & 0x200000))
        return 0;
    age.tick();
    if (!interrupt && stop_when_paused == 1 && pause_state && (pause_state->flags & 2))
        return 0;
    u8 *program = animation->resources[file]->scripts[script];
    bool pause = false;
    if (interrupt) {
        int target = find_event(program, interrupt);
        interrupt = 0;
        halted = 0;
        if (target >= 0) {
            Command &handler = fetch(program, target);
            saved.set(main.current);
            resume = position;
            main.set(handler.frame);
            position = target + handler.size;
            active = 1;
        } else if (fetch(program, position).op == 3) {
            main.move(-1.0f);
            pause = true;
        }
    }
    int budget = 4096;
    while (!pause) {
        if (--budget < 0)
            unsupported();
        Command &cmd = fetch(program, position);
        if (cmd.frame > main.current)
            break;
        switch (cmd.op) {
        case -1:
        case 1:
            active = 0;
            position = -1;
            return 1;
        case 2:
            position = -1;
            return 0;
        case 3:
        case 4:
            if (cmd.op == 4)
                active = 0;
            halted = 1;
            main--;
            pause = true;
            continue;
        case 0:
        case 5:
            break;
        case 6:
            main.shift(float(int(0u - unsigned(cmd.integer(*this, 0)))));
            break;
        case 7:
            main.restore(saved);
            position = resume;
            continue;
        case 200:
            main.set(cmd.arg(1).i);
            position = cmd.arg(0).i;
            continue;
        case 201: {
            int &counter = cmd.idst(*this);
            counter = int(unsigned(counter) - 1u);
            if (cmd.integer(*this, 0) > 0) {
                main.set(cmd.arg(2).i);
                position = cmd.arg(1).i;
                continue;
            }
            break;
        }
        default:
            if ((cmd.op >= 100 && cmd.op <= 110) || (cmd.op >= 112 && cmd.op <= 120) || cmd.op == 122 ||
                cmd.op == 123)
                cmd.calculate(*this);
            else if (cmd.op >= 202 && cmd.op <= 213) {
                if (cmd.branch(*this)) {
                    main.set(cmd.arg(3).i);
                    position = cmd.arg(2).i;
                    continue;
                }
            } else
                unsupported();
            break;
        }
        if (cmd.size < sizeof(Command))
            unsupported();
        position += cmd.size;
    }
    require_idle(*this);
    main.tick();
    return 0;
}
int Object::advance() {
    float speed = game_speed.rate;
    if (flags & 16)
        game_speed.rate = 1.f;
    float wait = ancestor_delay();
    if (wait > 0) {
        float scaled = speed - ancestor_delay() * speed;
        game_speed.rate = scaled < 0 ? 0 : scaled;
    }
    int result = execute();
    game_speed.rate = speed;
    return result;
}
