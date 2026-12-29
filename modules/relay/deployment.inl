// The live dispatch table has seven entries. Missing update/status/argument slots
// stay unavailable until their consuming code has been observed independently.
struct AttackOperations {
    SideAttack *(SideAttack::*destroy)(unsigned);
    int (SideAttack::*begin)(int);
    int (SideAttack::*step)();
    int (SideAttack::*status)();
    int (SideAttack::*retire)();
    int (SideAttack::*stop)();
    int (SideAttack::*extra)(int, int);
};
static_assert(sizeof(AttackOperations) == 28);
extern "C" const AttackOperations attack_base = {
    &SideAttack::f_40d000, &SideAttack::bind, nullptr, nullptr, nullptr, &SideAttack::f_40d030, nullptr};
__forceinline void clear_attack_time(Timer &t) {
    t.previous = 0;
    t.current = 0;
    t.fraction = 0.f;
    t.slot = 0;
    t.flags = 0;
}
SideAttack *SideAttack::f_417520() {
    ops = &attack_base;
    static_cast<volatile int &>(amount) = 0;
    clear_attack_time(age);
    clear_attack_time(wait);
    motion.reset();
    main_effect.v = 0;
    emission.v = 0;
    elapsed.previous = 0;
    elapsed.current = 0;
    elapsed.fraction = 0.f;
    elapsed.slot = 0;
    strength = 0;
    start_count = 0;
    offset.x = 0;
    offset.y = 0;
    offset.z = 0;
    spare[0].v = 0;
    spare[1].v = 0;
    elapsed.flags = 0;
    initial = 0;
    pending = 0;
    mode = 0;
    flags = 0;
    side_index = 0;
    side = nullptr;
    return this;
}
int SideAttack::f_4ed580() {
    initial = amount;
    pending = 0;
    strength = side->profile->level();
    start_count = 0;
    assign_time(elapsed, 0);
    return 0;
}
void EventRow::f_515200() {
    int i = 0;
    for (i = 0; i < lit(); ++i) {
        trigger(i, 20);
        trigger(i, 2);
    }
    if (drop_sides[side_index].control && drop_sides[side_index].control->active == 1 && i < 7) {
        trigger(i, 7);
        ++i;
    }
    if (remain() > 0 && i < 7) {
        trigger(i, 2);
        trigger(i, 17 + remain());
        ++i;
    }
    for (; i < 7; ++i)
        trigger(i, 3);
}
void SideAttack::f_4ed640() noexcept {
    ops = &attack_base;
    main_effect.dispose();
    emission.dispose();
    side->control->object = nullptr;
    side->control->active = 0;
    if (scene)
        scene->rows[side_index].f_515200();
}
template <class T> __forceinline SideAttack *release_attack(T *self, unsigned f) {
    self->f_4ed640();
    if (f & 1)
        release_sized(self, sizeof(T));
    return self;
}
SideAttack *SideAttack::f_40d000(unsigned f) { return release_attack(this, f); }
int SideAttack::f_40d030() {
    main_effect.dispose();
    emission.dispose();
    if (this) {
        (this->*ops->destroy)(0);
        return_storage(this);
    }
    return 0;
}
int SideAttack::retire() {
    animation->f_4cb830(emission, 1);
    animation->f_4cb830(main_effect, 1);
    (this->*ops->destroy)(0);
    return_storage(this);
    return 0;
}
int SideAttack::stop() { return (this->*ops->retire)(); }
