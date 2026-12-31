
void ExQueue::reset(ExChild *object) {
    head.initialize(object);
    tail=&head;
    depth=0;
    fill_slots(cursor,static_cast<ExNode *>(nullptr));
}
ExtraAttackCharaBaseInf::ExtraAttackCharaBaseInf() {
    age={};origin={};
    effect={};warning={};
    left_id=0;right_id=0;
    active=0;kind=0;timer=0;extra_level=0;boss_level=0;side=0;context=nullptr;
    children.reset(nullptr);
}

int ExtraAttackCharaBaseInf::support_417650(int side_number) {
    startup.assign(0);
    side=side_number;
    context=&drop_sides[side];
    age.assign(-1);
    timer=-1;
    return 0;
}
