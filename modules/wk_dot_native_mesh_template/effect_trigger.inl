
struct EffectTrigger {
    u8 prefix[16];
    Handle source, icons[3], highlight;
    u8 before_flags[0x7c - 0x24];
    unsigned flags;
    u8 before_side[0xbc - 0x80];
    int side;
    __declspec(dllexport) void support_4f6730();
};
struct TriggerBank {
    u8 prefix[0x360c];
    unsigned state;
};
extern "C" TriggerBank *trigger_bank;
void EffectTrigger::support_4f6730() {
    if (flags & 1) {
        trigger_bank->state |= 1;
        animation->support_4cb830(icons[0], 1);
        animation->support_4cb830(icons[1], 1);
        animation->support_4cb830(icons[2], 1);
        flags &= ~1u;
        source.dispose();
        auto &row = scene->trigger[side];
        flags &= ~0x20u;
        animation->support_4cb7a0(row.left, 3);
        animation->support_4cb7a0(row.right, 3);
        highlight.dispose();
        if (flags & 0x80)
            notice.enqueue(69, 0);
    }
}
