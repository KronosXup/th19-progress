inline void Scripts::prepare_template_slot(int id) {
    Record &o=originals[id];
    if(!programs[id]) clear_bytes(&o,0,sizeof(o)); else {
    o.f_404cf0();
    o.initial.script_id = short(id);
    o.initial.file = file;
    o.initial.other_file = file;
    o.initial.flags.flips = 0;
    o.initial.flags.enabled = 2;
    o.initial.script = id;
    o.initial.position = 0;
    start(o.second);
    start(o.first);
    o.initial.flags.active = 0;
    }
}

// A material chunk is consumed on one pump call; templates are initialized on the last.
Scripts *Manager::f_4ce490(Scripts *bank) {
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
        surface_base+=entry->sprites;
        script_base+=entry->scripts;
        if (!entry->next_offset) break;
        entry=reinterpret_cast<ResourceChunk *>(reinterpret_cast<u8*>(entry)+entry->next_offset);
        ++frame;
        if(frame==static_cast<int>(bank->blocked) || loaded) {++bank->blocked;return bank;}
    }
    for (int i=0;i<bank->template_count;++i) {
        Record *o=&bank->originals[i];
        o->f_404cf0();
        bank->prepare_template_slot(i);
        start(bank->originals[i].first,-1);
        start(bank->originals[i].second,-1);
        bank->originals[i].advance();
    }
    bank->blocked=0;
    return bank;
}
