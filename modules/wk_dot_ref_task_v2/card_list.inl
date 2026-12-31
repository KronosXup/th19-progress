int CardMenu::support_4e09b0(int id) {
    for (int i=0; i<length; ++i)
        if (list_ids[i] == id) return i;
    return 0;
}
int CardMenu::support_4e0ee0() {
    auto *node=drop_sides[0].watch->root.next;
    if (mode) {
        for (int i=0; i<drop_sides[0].watch->list_count; ++i, node=node->next)
            refs[i]=reinterpret_cast<CardRef *>(node->receiver);
    } else {
        for (int i=0; i<drop_sides[0].watch->list_count; ++i, node=node->next)
            refs[drop_sides[0].watch->list_count-i-1]=reinterpret_cast<CardRef *>(node->receiver);
    }
    count=drop_sides[0].watch->list_count;
    return 0;
}
static_assert(__builtin_offsetof(CardMenu,list_ids)==0x308 && __builtin_offsetof(CardMenu,count)==0x3a4);
static_assert(__builtin_offsetof(AbilityInf,list_count)==0x2c && (__builtin_offsetof(AbilityInf,root)+__builtin_offsetof(DropObserver,next))==0x20);
