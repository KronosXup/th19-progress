
struct EffectTrigger {
    u8 prefix[16];
    Handle source, icons[3], highlight;
    u8 before_flags[0x7c - 0x24];
    unsigned flags;
    u8 before_side[0xbc - 0x80];
    int side;
    void f_4f6730();
};
struct TriggerBank {
    u8 prefix[0x360c];
    unsigned state;
};
extern "C" TriggerBank *trigger_bank;
void EffectTrigger::f_4f6730() {
    if (flags & 1) {
        trigger_bank->state |= 1;
        animation->f_4cb830(icons[0], 1);
        animation->f_4cb830(icons[1], 1);
        animation->f_4cb830(icons[2], 1);
        flags &= ~1u;
        source.dispose();
        auto &row = scene->trigger[side];
        flags &= ~0x20u;
        row.entries[10].f_4cb500(3);
        row.entries[11].f_4cb500(3);
        highlight.dispose();
        if (flags & 0x80)
            notice.enqueue(69, 0);
    }
}

void Manager::f_40a6e0(int side) {
    animation->pool = side;
}
int Profile::set_lives(int value) {
    lives = value;
    return current_lives();
}
static_assert(__builtin_offsetof(Manager, pool) == 0x710);
static_assert(__builtin_offsetof(DropSide, player) == 4 && sizeof(DropSide) == 60);
struct EnemyEffectCommand {
    struct Side {
        u8 before_trigger[0x10];
        EffectTrigger *trigger;
    };
    struct DropSwitch {
        int base, first, second, total, unknown, pending;
        unsigned flags;
        void set(unsigned value) { flags = (flags & ~1u) | (value & 1u); }
    };
    u8 before_switch[0x5008];
    DropSwitch drop;
    u8 before_side[0x5638 - 0x5008 - sizeof(DropSwitch)];
    int side_index;
    Side *side;
    // Entry after the existing operand clients have resolved their values.
    __declspec(dllexport) unsigned effects(CreditQueue *queue, Bank *bank, int command, int script,
                                           const Vec *world, float offset_x, float offset_y, float angle);
};
static_assert(__builtin_offsetof(EnemyEffectCommand, side) == 0x563c);
static_assert(__builtin_offsetof(EnemyEffectCommand, drop) == 0x5008);
static_assert(__builtin_offsetof(EnemyEffectCommand::DropSwitch, flags) == 0x18);

// The standalone queue accepts only the four animation commands.
// The enemy caller also carries the owner required by 523 and 562.
inline unsigned emit_command(EnemyEffectCommand *owner, CreditQueue *queue, Bank *bank, int command,
                             int script, const Vec *world, float offset_x, float offset_y, float angle) {
    switch (command) {
    case 307:
        return queue->f_410000(bank->f_40ff60(0, script, world, 0.f, -1, nullptr));
    case 308:
        return queue->f_410000(bank->f_40ff30(0, script, -1, nullptr));
    case 314:
        return queue->f_410000(bank->f_40a490(0, script, world, 0.f, -1, nullptr));
    case 338: {
        Vec pos = emitter_point(*world, {offset_x, offset_y});
        return queue->f_410000(bank->f_40ff60(0, script, &pos, angle, -1, nullptr));
    }
    case 523:
        if (!owner)
            return 0;
        owner->side->trigger->f_4f6730();
        owner->drop.set(0);
        return 0;
    case 562:
        if (owner)
            owner->drop.set(script);
        return 0;
    case 1036:
        if (owner) {
            animation->f_40a6e0(1 - owner->side_index);
            drop_sides[1 - owner->side_index].profile->set_lives(0);
            drop_sides[1 - owner->side_index].player->apply_life_loss();
            animation->f_40a6e0(owner->side_index);
        }
        return 0;
    default:
        return 0;
    }
}

unsigned EnemyEffectCommand::effects(CreditQueue *queue, Bank *bank, int command, int script,
                                     const Vec *world, float x, float y, float angle) {
    return emit_command(this, queue, bank, command, script, world, x, y, angle);
}
unsigned CreditQueue::register_effect(Bank *bank, int command, int script, const Vec *world, float x,
                                      float y, float angle) {
    return emit_command(nullptr, this, bank, command, script, world, x, y, angle);
}
