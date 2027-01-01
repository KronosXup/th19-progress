float __fastcall FieldPair::f_407390(const FieldPair &v) const {
    float dy = y - v.y;
    float dx = x - v.x;
    return dx * dx + dy * dy;
}
extern "C" __declspec(dllexport) void distance2(float *out, FieldPair *a, const FieldPair *b) {
    *out = a->f_407390(*b);
}
void ViewportState::f_40f7e0(float amount) { setting = amount; }
extern "C" __declspec(dllexport) void set_screen(ViewportState *a, float v) { a->f_40f7e0(v); }
__declspec(dllexport) int f_408110() { return world->mode && (world->mode->bits & 2); }
__declspec(dllexport) int f_40f7c0() { return timeline->active->numeric; }
void EnemyManager::f_40f810(unsigned i, const Enemy *source) {
    unsigned k = source ? source->id : 0;
    if (i >= 16)
        out_of_range();
    keys[i].id = k;
}
void Condition::support_410040(unsigned amount) {
    auto &score = ::score.points;
    score += static_cast<unsigned __int64>(amount) / 10;
    if (score >= 1000000000)
        score = 999999999;
}
static __forceinline void write_label(char *dst, const char *src) {
    if (src)
        copy_text(dst, 64, src);
    else
        *dst = 0;
}
void Enemy::f_50d080(unsigned i, int threshold, unsigned arg, const char *label) {
    if (i >= 8)
        out_of_range();
    Interrupt &entry = rule[i];
    entry.at = threshold;
    if (threshold >= 0) {
        entry.arg = arg;
        write_label(entry.label, label);
        write_label(entry.alternate, label);
    }
}
void Enemy::f_50d0f0(unsigned i, const char *label) {
    if (label) {
        if (i >= 8)
            out_of_range();
        copy_text(rule[i].alternate, 64, label);
    } else
        rule[i].alternate[0] = 0;
}
int EnemyManager::f_50d380(unsigned i) const {
    if (i == 29)
        return combat->field;
    if (i == 0)
        return side->view->field;
    if (i == 1)
        return side->team->field;
    if (i >= 30)
        out_of_range();
    return user_fields[i];
}
