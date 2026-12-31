
static_assert(sizeof(Settings) == 0x54 && __builtin_offsetof(Settings, side) == 0x3c &&
              __builtin_offsetof(Settings, mark) == 0x48 &&
              __builtin_offsetof(Settings, override_tangents) == 0x4c);
static_assert(__builtin_offsetof(Configured, start_pos) == 0x70 &&
              __builtin_offsetof(Configured, path) == 0xb8 &&
              __builtin_offsetof(Configured, overlay) == 0x13c);
static_assert(__builtin_offsetof(Object, actor_data) == 0x620);
struct Arc : Configured {
    Word other_kind;
    Word mark;
    __forceinline static const float &ratio() { return magnification; }
    __forceinline static void convert(Vec &dst, const Vec &src, int side) {
        float offset = side == 0 ? -296.f / 2.f - 8.f : 296.f / 2.f + 8.f;
        dst.x = src.x + 320.f + offset;
        dst.y = src.y + 16.f;
        dst.z = 0.f;
        dst.x *= ratio();
        dst.y *= ratio();
    }
    __declspec(dllexport) int support_41cbb0(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 70 + (rng1.support_401960() % 60);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);

        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        Handle h;
        Bank *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->support_4cb960(&h, bank->number, 31, &start_pos.pos, 0.f, -1, 0, nullptr);
        main_effect = h;
        auto *o = animation->lookup(main_effect);
        if (!o)
            main_effect.v = 0;
        o->scale = 6;
        return 0;
    }
    __declspec(dllexport) int support_419720(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 50 + (rng1.support_401960() % 40);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);

        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        auto *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->instantiate_overlay(&overlay, 14);
        return 0;
    }
    __declspec(dllexport) int support_41fe00(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 70 + (rng1.support_401960() % 60);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        mark = input->mark;
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        Handle h;
        Bank *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->support_4cb960(&h, bank->number, 13, &start_pos.pos, 0.f, -1, 0, nullptr);
        main_effect = h;
        return 0;
    }
    __declspec(dllexport) int support_421a90(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 70 + (rng1.support_401960() % 60);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        mark = input->mark;
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        Handle h;
        Bank *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->support_4cb960(&h, bank->number, 14, &start_pos.pos, 0.f, -1, 0, nullptr);
        main_effect = h;
        return 0;
    }
    __declspec(dllexport) int support_4239f0(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 70 + (rng1.support_401960() % 60);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        mark = input->mark;
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        Handle h;
        Bank *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->support_4cb960(&h, bank->number, 18, &start_pos.pos, 0.f, -1, 0, nullptr);
        main_effect = h;
        return 0;
    }
    __declspec(dllexport) int support_426700(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 70 + (rng1.support_401960() % 60);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        mark = input->mark;
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        Handle h;
        Bank *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->support_4cb960(&h, bank->number, 12, &start_pos.pos, 0.f, -1, 0, nullptr);
        main_effect = h;
        return 0;
    }
    __declspec(dllexport) int support_428350(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 70 + (rng1.support_401960() % 60);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        mark = input->mark;
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        Handle h;
        Bank *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->support_4cb960(&h, bank->number, 17, &start_pos.pos, 0.f, -1, 0, nullptr);
        main_effect = h;
        return 0;
    }
    __declspec(dllexport) int support_42b330(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 70 + (rng1.support_401960() % 60);
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        mark = input->mark;
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        Vec start = start_pos.pos;
        path.support_407ba0(duration, 8, &start, &end_pos, &begin, &end);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        Handle h;
        Bank *bank = drop_sides[1 - binding.index].focus_gate->effects;
        bank->support_4cb960(&h, bank->number, 15, &start_pos.pos, 0.f, -1, 0, nullptr);
        main_effect = h;
        return 0;
    }
};
static_assert(__builtin_offsetof(Arc, mark) == 0x780);
static_assert(__builtin_offsetof(DropSide, focus_gate) == 8 &&
              __builtin_offsetof(FocusGate, effects) == 0x4adc);