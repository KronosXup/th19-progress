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
        return (mask & (1u << n)) ? o.support_4c1600(v) : v;
    }
    float number(Object &o, unsigned n) {
        float v = arg(n).f;
        return (mask & (1u << n)) ? o.support_4c1760(v) : v;
    }
    int &idst(Object &o) { return *o.support_4c1400(&arg(0).i, mask, 0); }
    float &fdst(Object &o) { return *o.support_4c14c0(&arg(0).f, mask, 0); }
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
} // namespace Script
#include "local_commands.inl"
struct ClockScope {
    float saved;
    ClockScope() : saved(game_speed.rate) {}
    ~ClockScope() noexcept { game_speed.rate = saved; }
};
extern "C" __declspec(dllexport) int __cdecl field_sprite(const Object *,int);
int Object::advance() {
    ClockScope scope;
    if (flags & 16)
        game_speed.rate = 1.f;
    if (ancestor_delay() > 0) {
        game_speed.rate = scope.saved - ancestor_delay() * scope.saved;
        if (game_speed.rate < 0.f)
            game_speed.rate = 0.f;
    }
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
        Object &o = *this;
        switch (cmd.op) {
        case 124:
        case 125: {
            float input = cmd.number(o, 1);
            float value = float(cmd.op == 124 ? runtime_sin(input) : runtime_cos(input));
            cmd.fdst(o) = value;
            break;
        }
        case 300:
        case 301:
        case 319: {
            o.active = 1;
            int n;
            if (cmd.op==301) {
                const int first=cmd.integer(o,0);
                const unsigned count=static_cast<unsigned>(cmd.integer(o,1));
                n=static_cast<int>(static_cast<unsigned>(first)+rng4.next()%count);
            } else if (cmd.op==319) {
                const float direction=o.angle.z;
                const float quarter=pi/4.f;
                const float outer=pi/2.f+quarter;
                const int slot=direction>-quarter && direction<quarter ? 0 :
                    direction>=quarter && direction<outer ? 3 :
                    direction<=-quarter && direction>-outer ? 2 : 1;
                n=cmd.integer(o,slot);
            } else n=cmd.integer(o,0);
            if (o.callback == 1) n = field_sprite(&o,n);
            else if (o.callback) unsupported();
            if (n < 0) {
                if (!secondary_resources || !secondary_resources->defaultBank)
                    unsupported();
                secondary_resources->defaultBank->support_4c1c20(&o, 0x120);
            } else
                animation->resources[o.file]->support_4c1c20(&o, n);
            o.pose_start = o.main.current;
            break;
        }
        case 302:
            o.style = u8(cmd.arg(0).i);
            o.style_index = 0;
            if (o.style == 10)
                unsupported();
            break;
        case 303:
            o.mode = u8(cmd.arg(0).i);
            break;
        case 304:
            o.support_4d0b30(u8(cmd.arg(0).i));
            break;
        case 305:
            bits(o, 1, u8(cmd.arg(0).i));
            break;
        case 307:
            bits(o, 0x20, u8(cmd.arg(0).i));
            break;
        case 308:
            o.stretch.x *= -1.f;
            o.flips ^= 1;
            o.size_dirty = 1;
            break;
        case 309:
            o.stretch.y *= -1.f;
            o.flips ^= 2;
            o.size_dirty = 1;
            break;
        case 310:
            o.active = u8(cmd.arg(0).i);
            break;
        case 311:
            o.style_flags = u8(cmd.arg(0).i);
            break;
        case 312:
            o.g[4] = u8(cmd.integer(o, 0));
            o.g[3] = u8(cmd.integer(o, 1));
            break;
        case 313:
            o.scale = u8(cmd.integer(o, 0));
            o.flags |= 0x80000;
            break;
        case 314:
            bits(o, 2, cmd.integer(o, 0));
            break;
        case 315:
            bits(o, 0x100000, u8(cmd.arg(0).i));
            break;
        case 316:
            o.visible = 1;
            break;
        case 317:
            o.visible = 0;
            break;
        case 318:
            bits(o, 0x40000, cmd.integer(o, 0));
            break;
        case 400:
            ((o.flags & 4) ? o.offset : o.pos) = read_vec(cmd, o, 0);
            break;
        case 401:
            o.angle = read_vec(cmd, o, 0);
            o.rotate_dirty = 1;
            break;
        case 402:
            o.stretch.x = cmd.number(o, 0);
            o.stretch.y = cmd.number(o, 1);
            o.size_dirty = 1;
            break;
        case 403:
            o.alpha_value = u8(cmd.integer(o, 0));
            break;
        case 404:
            o.red = u8(cmd.integer(o, 0));
            o.green = u8(cmd.integer(o, 1));
            o.blue = u8(cmd.integer(o, 2));
            break;
        case 405:
            o.alpha2 = u8(cmd.integer(o, 0));
            break;
        case 406:
            o.red2 = u8(cmd.integer(o, 0));
            o.green2 = u8(cmd.integer(o, 1));
            o.blue2 = u8(cmd.integer(o, 2));
            break;
        case 407:
        case 410: {
            int n = cmd.integer(o, 0), method = cmd.arg(1).i;
            Vec dest = read_vec(cmd, o, 2);
            auto &t = cmd.op == 407 ? o.path : o.rotate;
            Vec first = cmd.op == 410 ? o.angle : ((o.flags & 4) ? o.offset : o.pos);
            begin(t, n, method, first, dest);
            t.a = t.b = Vec{};
            if (cmd.op == 410)
                o.rotate_dirty = 1;
            break;
        }
        case 408:
        case 413: {
            int n = cmd.integer(o, 0), method = u8(cmd.arg(1).i);
            int red = u8(cmd.integer(o, 2)), green = u8(cmd.integer(o, 3)), blue = u8(cmd.integer(o, 4));
            Channels end{blue, green, red};
            if (cmd.op == 408)
                begin(o.color, n, method, Channels{o.blue, o.green, o.red}, end);
            else {
                begin(o.tint, n, method, Channels{o.blue2, o.green2, o.red2}, end);
                if (!o.g[0])
                    o.g[0] = 1;
            }
            break;
        }
        case 409:
        case 414: {
            int n = cmd.integer(o, 0), method = u8(cmd.arg(1).i);
            u8 end = u8(cmd.integer(o, 2));
            if (cmd.op == 409)
                o.fade(n, method, o.alpha_value, end);
            else {
                begin(o.opacity, n, method, int(o.alpha2), int(end));
                if (!o.g[0])
                    o.g[0] = 1;
            }
            break;
        }
        case 412:
        case 430: {
            int n = cmd.integer(o, 0), method = u8(cmd.arg(1).i);
            Pair dest;
            dest.x = cmd.number(o, 2);
            dest.y = cmd.number(o, 3);
            if (cmd.op == 412) {
                begin(o.size_a, n, method, o.stretch, dest);
                o.size_dirty = 1;
            } else {
                begin(o.slide, n, method, o.pivot, dest);
                o.offset_dirty = 1;
            }
            break;
        }
        case 415:
            o.spin = read_vec(cmd, o, 0);
            o.flags |= 0x8000;
            break;
        case 416:
            o.grow.x = cmd.number(o, 0);
            o.grow.y = cmd.number(o, 1);
            o.flags |= 0x8000;
            break;
        case 420: {
            int n = cmd.integer(o, 0);
            Vec a = read_vec(cmd, o, 1);
            Vec target = read_vec(cmd, o, 4);
            Vec b = read_vec(cmd, o, 7);
            begin(o.path, n, 8, o.flags & 4 ? o.offset : o.pos, target);
            o.path.a = a;
            o.path.b = b;
            break;
        }
        case 421:
            o.g[1] = u8(cmd.arg(0).i);
            o.g[2] = u8(unsigned(cmd.arg(0).i) >> 16);
            break;
        case 423:
            o.g[0] = u8(cmd.arg(0).i);
            break;
        case 424:
            o.g[6] = u8(cmd.arg(0).i);
            break;
        case 429:
            o.pivot.x = cmd.number(o, 0);
            o.pivot.y = cmd.number(o, 1);
            o.offset_dirty = 1;
            break;
        case 431:
            bits(o, 8, u8(cmd.arg(0).i));
            break;
        case 432:
            bits(o, 16, cmd.integer(o, 0));
            break;
        case 434:
            o.secondary.x = cmd.number(o, 0);
            o.secondary.y = cmd.number(o, 1);
            o.size_dirty = 1;
            break;
        case 438:
            o.viewport = u8(cmd.arg(0).i);
            break;
        case 500:
        case 501:
        case 502:
        case 503: {
            Handle h;
            unsigned mode = cmd.op == 500 ? 0 : cmd.op == 501 ? 4 : cmd.op == 502 ? 2 : 6;
            animation->resources[o.file]->support_4d0770(&h, cmd.integer(o, 0), &o, mode);
            break;
        }
        case 504: {
            Handle h;
            animation->resources[o.file]->support_4d09b0(&h, cmd.integer(o, 0), &o, 0);
            break;
        }
        case 600:
        case 602:
            o.style = cmd.op == 600 ? 9 : 14;
            set_segments(o, cmd.integer(o, 0));
            break;
        case 603:
        case 606:
            o.style = cmd.op == 603 ? 16 : 20;
            o.width = cmd.number(o, 0);
            o.height = cmd.number(o, 1);
            break;
        case 604:
            o.style = 17;
            o.width = cmd.number(o, 0);
            o.integers[0] = cmd.integer(o, 1);
            break;
        case 615:
        case 616:
            o.style = cmd.op == 615 ? 29 : 30;
            o.width = cmd.number(o, 0);
            o.height = cmd.number(o, 1);
            o.integers[0] = cmd.integer(o, 2);
            break;
        case 507:
            bits(o, 0x100, cmd.integer(o, 0));
            break;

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
    finish(*this);
    main.tick();
    return 0;
}
