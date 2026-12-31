static_assert(__builtin_offsetof(AbilityInf,strip_age)==0x28c);
static_assert(__builtin_offsetof(AbilityInf,strip)==0x2a0);
static_assert(__builtin_offsetof(AbilityInf,resources_loaded)==0xea8);
static_assert(__builtin_offsetof(AbilityInf,owner)==0x1004);
int AbilityInf::support_4dd680(AbilityInf *watch) {
    for (auto *node=watch->root.next; node; node=node->next)
        node->receiver->draw();
    return 1;
}
int AbilityInf::draw_cards() {
    for (auto *node=root.next; node; node=node->next)
        node->receiver->draw();
    return 1;
}
inline int AbilityInf::update_cards() {
    if(!pause_state || !pause_state->update || !(pause_state->update->flags&2))
        return 1;
    if(!resources_loaded || ((pause_state->flags>>7)&1))
        return 1;
    for(auto *node=root.next;node;node=node->next)
        node->receiver->op12();
    if(!animation->lookup(main_icon))
        main_icon.v=0;
    CardPlayer *player=owner->card_player;
    if(!strip_open) {
        if(player && player->y>448.f-80.f && double(player->x)<-96.0) {
            for(int i=0;i<list_count;++i)
                animation->support_4cb7a0(strip[i],5);
            strip_open=1;
        }
    } else if(player && (player->y<448.f-96.f || player->x>-80.f)) {
        for(int i=0;i<list_count;++i)
            animation->support_4cb7a0(strip[i],4);
        strip_open=0;
    }
    strip_age++;
    return 1;
}
int AbilityInf::on_update(AbilityInf *watch) { return watch->update_cards(); }
int AbilityInf::tick_cards() { return update_cards(); }
