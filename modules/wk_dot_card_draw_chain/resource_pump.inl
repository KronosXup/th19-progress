// A material chunk is consumed on one pump call; templates are initialized on the last.
Bank *Manager::pump_resources(Bank *bank) {
    int frame = 0;
    auto *entry = bank->archive;
    int script_base = 0;
    int surface_base = 0;
    int entry_index = 0;
    int loaded=0;
    bank->archive=entry;
    for (;;) {
        if (frame==static_cast<int>(bank->blocked)-1) {
            if (load_chunk(bank,entry_index,surface_base,script_base,entry)<0) {
                bank->blocked=0; return nullptr;
            }
            loaded=1;
        }
        ++entry_index;
        surface_base+=entry->sprite_count;
        script_base+=entry->script_count;
        if (!entry->next_offset) break;
        entry=reinterpret_cast<ResourceChunk *>(reinterpret_cast<u8*>(entry)+entry->next_offset);
        ++frame;
        if(frame==static_cast<int>(bank->blocked) || loaded) {++bank->blocked;return bank;}
    }
    for (int i=0;i<bank->template_count;++i) {
        Object *o=&bank->originals[i];
        o->support_404cf0();
        bank->prepare_template_slot(i);
        start(bank->originals[i].main,-1);
        start(bank->originals[i].age,-1);
        bank->originals[i].advance();
    }
    bank->blocked=0;
    return bank;
}
