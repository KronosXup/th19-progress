Object *Object::child_by_id(int id, int skip) {
    for (auto *n = &relations[1]; n; n = n->edges.next) {
        auto *o = n->object;
        if (!o || o == this)
            continue;
        if (o->script_id == id || id == -1) {
            if (!skip)
                return o;
            --skip;
        }
        if (o->relations[1].edges.next) {
            auto *found = o->child_by_id(id, skip);
            if (found)
                return found;
        }
        if (script_id == -2 && !n->edges.next)
            return n->object;
    }
    return nullptr;
}
Object *Handle::f_4caed0(int id, int skip) {
    auto *manager = animation;
    if (!manager->lookup(*this)) {
        v = 0;
        return nullptr;
    }
    auto *object = manager->find_now(*this);
    if (!object)
        v = 0;
    return object->child_by_id(id, skip);
}
