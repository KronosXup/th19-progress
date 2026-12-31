extern "C" __declspec(noreturn) void __cdecl actor_index_error();
inline SpawnContext *ActorRef::get() {
    SpawnContext *found=nullptr;
    if(arrival_sides[0].manager)found=arrival_sides[0].manager->lookup(id);
    if(!found && arrival_sides[1].manager)found=arrival_sides[1].manager->lookup(id);
    return found;
}
SpawnContext *ArrivalManager::tracked(unsigned i) {
    if(i>=16)actor_index_error();
    return tracked_actors[i].get();
}

float *SpawnContext::resolve_fdst(int id) {
    switch (id) {
    case -9981: return &enemy.spawn_inherited.floats[0];
    case -9980: return &enemy.spawn_inherited.floats[1];
    case -9979: return &enemy.spawn_inherited.floats[2];
    case -9978: return &enemy.spawn_inherited.floats[3];
    case -9935: return &enemy.spawn_inherited.floats[4+0];
    case -9934: return &enemy.spawn_inherited.floats[4+1];
    case -9933: return &enemy.spawn_inherited.floats[4+2];
    case -9932: return &enemy.spawn_inherited.floats[4+3];
    case -9939:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.floats[0];
    }
    case -9938:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.floats[1];
    }
    case -9937:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.floats[2];
    }
    case -9936:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.floats[3];
    }
    case -9922: return &side->manager->script_floats[0];
    case -9921: return &side->manager->script_floats[1];
    case -9920: return &side->manager->script_floats[2];
    case -9919: return &side->manager->script_floats[3];
    case -9918: return &side->manager->script_floats[4];
    case -9917: return &side->manager->script_floats[5];
    case -9916: return &side->manager->script_floats[6];
    case -9915: return &side->manager->script_floats[7];
    case -9995: return &enemy.controlled[0].pos.x;
    case -9994: return &enemy.controlled[0].pos.y;
    case -9993: return &enemy.controlled[1].pos.x;
    case -9992: return &enemy.controlled[1].pos.y;
    default: return nullptr;
    }
}

int *SpawnContext::resolve_idst(int id) {
    switch (id) {
    case -9985: return &enemy.spawn_inherited.integers[0];
    case -9984: return &enemy.spawn_inherited.integers[1];
    case -9983: return &enemy.spawn_inherited.integers[2];
    case -9982: return &enemy.spawn_inherited.integers[3];
    case -9949: return &side->manager->script_stage[0];
    case -9948: return &side->manager->script_stage[1];
    case -9947: return &side->manager->script_stage[2];
    case -9943:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.integers[0];
    }
    case -9942:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.integers[1];
    }
    case -9941:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.integers[2];
    }
    case -9940:  {
        auto *owner=this;
        if (side->manager->tracked(0)) owner=side->manager->tracked(0);
        return &owner->enemy.spawn_inherited.integers[3];
    }
    case -9926: return &side->manager->script_integers[0];
    case -9925: return &side->manager->script_integers[1];
    case -9924: return &side->manager->script_integers[2];
    case -9923: return &side->manager->script_integers[3];
    case -9895: return &script_globals[0];
    case -9894: return &script_globals[1];
    case -9893: return &script_globals[2];
    case -9892: return &script_globals[3];
    default: return nullptr;
    }
}
