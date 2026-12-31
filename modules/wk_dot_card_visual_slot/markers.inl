static_assert(__builtin_offsetof(Profile, owner) == 0xc0 && __builtin_offsetof(Profile, limit) == 0x74);
__forceinline void Profile::redraw() {
    if (scene)
        scene->rows[owner].support_515200();
}
void Profile::support_537820(int value) {
    active = value;
    restrict_uses();
}
void Profile::support_537af0() { spend(); }
void Profile::support_537b90(int) {
    if (active >= active_limit()) {
        pending = 0;
        return;
    }
    notice.enqueue(46, 0);
    if (++pending >= 3) {
        pending = 0;
        gain(1, 1);
    }
    redraw();
}
void Profile::gain(int amount, int notify) {
    active += amount;
    if (active >= active_limit())
        pending = 0;
    if (active > active_limit())
        active = active_limit();
    else if (notify)
        notice.enqueue(46, 0);
    redraw();
}
