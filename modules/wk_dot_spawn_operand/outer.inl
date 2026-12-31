int SpawnContext::f_508f20() {
    if (enemy.slowdown <= 0.f) {
        if (enemy.status_flags & 0x10000) {
            Handle *handle = enemy.handles;
            int remaining = 16;
            do {
                Object *vm = animation->lookup(*handle);
                if (!vm)
                    handle->v = 0;
                else
                    vm->host_slowdown = 0.f;
                ++handle;
            } while (--remaining);
        }
        return enemy.refresh();
    }
    float previous = motion_scale;
    float value = previous - previous * enemy.slowdown;
    value = value < 0.f ? 0.f : value;
    motion_scale = value > 1.f ? 1.f : value;
    Handle *handle = enemy.handles;
    int remaining = 16;
    do {
        Object *vm = animation->lookup(*handle);
        if (!vm)
            handle->v = 0;
        else
            vm->host_slowdown = enemy.slowdown;
        ++handle;
    } while (--remaining);
    int result = enemy.refresh();
    motion_scale = previous;
    enemy.status_flags |= 0x10000;
    return result;
}
int SpawnContext::f_50d2e0() {
    if (script_flags & 1u)
        return 0;
    script_flags |= 1u;
    if (enemy.slowdown <= 0.f)
        return enemy.f_509030();
    float previous = motion_scale;
    float next = previous - previous * enemy.slowdown;
    next = 0.f > next ? 0.f : next;
    motion_scale = 1.f < next ? 1.f : next;
    int result = enemy.f_509030();
    motion_scale = previous;
    enemy.status_flags |= 0x10000u;
    return result;
}
