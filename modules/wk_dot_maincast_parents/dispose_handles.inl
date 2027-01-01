void Manager::support_4cb710(Object *obj) {
    if (obj) {
        obj->state = 1;
        for (Link *child = obj->relations[1].edges.next; child; child = child->edges.next)
            support_4cb710(child->object);
    }
}
void Handle::support_4cb3d0() {
    Manager *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        obj->state = 1;
        for (Link *child = obj->relations[1].edges.next; child; child = child->edges.next)
            pool->support_4cb710(child->object);
    }
    v = 0;
}
