void Manager::f_4cb710(Object *obj) {
    if (obj) {
        obj->state = 1;
        for (Link *child = obj->relations[1].edges.next; child; child = child->edges.next)
            f_4cb710(child->object);
    }
}
void Handle::f_4cb3d0() {
    Manager *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        obj->state = 1;
        for (Link *child = obj->relations[1].edges.next; child; child = child->edges.next)
            pool->f_4cb710(child->object);
    }
    v = 0;
}
