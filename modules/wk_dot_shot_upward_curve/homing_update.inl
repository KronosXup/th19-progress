int ShotEnemy::support_42fc50() const { return !targetable(); }
int AttackSlot::support_54dc40() {
    if (active==2) return 0;
    auto *m=context->focus_gate;
    if (m) {
        if (!target_id) {
            const Vec pos=motion.pos;
            target_id=m->support_508530(pos,256.f).value;
        }
        if (target_id && context->focus_gate->enemies.contains(target_id)) {
            auto *target=target_id.support_50d3e0();
            if (!target->support_42fc50()) {
                const float desired=angle_from_shot(motion.pos,target->position);
                const float delta=support_403b70(desired,motion.heading.value);
                float next=motion.speed;
                if (life.current>=60) {
                    motion.speed=next+.2f;
                    return 0;
                }
                if (float(runtime_abs(delta))>=pi/4.f) {
                    next-=.2f;
                    if (next<4.f) next=4.f;
                } else if (float(runtime_abs(delta))<pi/12.f) {
                    next+=.2f;
                    if (next>16.f) next=16.f;
                }
                motion.set_heading(motion.heading.added(.08f*delta).value);
                motion.speed=next;
                return 0;
            }
        }
    }
    target_id=0u;
    float next=motion.speed+.1f;
    motion.speed=next>16.f?16.f:next;
    return 0;
}

int AttackSlot::support_54def0(int) { target_id=0u;return 0; }

// The side's target iterator is shared with the other real homing updates.
ShotEnemy *FocusGate::support_40eab0() { auto *n=enemies.first();return n?n->object:nullptr; }
void FocusGate::support_40ea60() { enemies.end(); }
int AttackSlot::support_54c080() {
    if(active==2) return 0;
    if (!(flags&0x3cu)) {
        if(!context->focus_gate) target_id=0u;
        else if(!target_id) {
            const Pair here={motion.pos.x,motion.pos.y};
            for (auto *enemy=context->focus_gate->support_40eab0();enemy;
                 enemy=context->focus_gate->next_target()) {
                if ((enemy->render_flags&1) || !enemy->targetable()) continue;
                const auto &p=enemy->position;
                if (here.y>=p.y-16.f && here.y<=p.y+16.f &&
                    (here.x<=p.x-16.f || here.x>=p.x+16.f)) {
                    flags=(flags&~0x38u)|4u;
                    animation->support_4cb830(display,2);
                    set_pool_clock(lock_age,0);
                    motion.speed=0.f;
                    locked_at=p;
                    break;
                }
            }
            context->focus_gate->support_40ea60();
        }
    }
    if ((flags&0x3cu)==4u) {
        if(lock_age.current==4) {
            motion.set_heading(motion.pos.x>locked_at.x ? -pi : 0.f);
            motion.speed=14.f;
            flags=(flags&~0x34u)|8u;
        }
        lock_age.add(1.f);
    }
    return 0;
}
static_assert(__builtin_offsetof(AttackSlot,lock_age)==0x2c &&
              __builtin_offsetof(AttackSlot,locked_at)==0x100);
